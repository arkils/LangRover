"""Distance check used when a motion is about to run.

Navigation and the text fallback replace a forbidden move with a 45 degree
turn toward the more open allowed side, or a stop. A greeting does not.
It runs clear steps, then stops at the first blocked step.
"""

from typing import Optional, Sequence, Tuple

from langrover.actions.base import RobotActions
from langrover.config import Config
from langrover.world.state import WorldState

AVOIDANCE_DEGREES = 45
MotionStep = Tuple[str, Optional[int]]


def distance_limits(config: Optional[Config] = None) -> tuple[int, int]:
    """Return ``(min_safe_cm, critical_cm)`` from ``Config``."""
    cfg = config if config is not None else Config()
    return cfg.MIN_SAFE_DISTANCE_CM, cfg.CRITICAL_DISTANCE_CM


def drive(
    world_state: WorldState,
    robot_actions: RobotActions,
    kind: str,
    amount: int,
    config: Optional[Config] = None,
) -> str:
    """Run a navigation or fallback move, or the turn-or-stop replacement."""
    if kind == "stop" or _requested_is_allowed(world_state, kind, config):
        return _run(robot_actions, kind, amount)

    choice = _avoidance(world_state, distance_limits(config)[1])
    if choice == "left":
        robot_actions.turn_left(AVOIDANCE_DEGREES)
        return f"Turned left {AVOIDANCE_DEGREES} degrees"
    if choice == "right":
        robot_actions.turn_right(AVOIDANCE_DEGREES)
        return f"Turned right {AVOIDANCE_DEGREES} degrees"
    robot_actions.stop()
    return "Robot stopped"


def run_greeting_steps(
    world_state: WorldState,
    robot_actions: RobotActions,
    steps: Sequence[MotionStep],
    config: Optional[Config] = None,
) -> None:
    """Run greeting motions until the first blocked step, then stop."""
    for kind, amount in steps:
        if kind != "stop" and not _requested_is_allowed(world_state, kind, config):
            robot_actions.stop()
            return
        _run(robot_actions, kind, amount or 0)


def _requested_is_allowed(
    world_state: WorldState,
    kind: str,
    config: Optional[Config],
) -> bool:
    min_safe, critical = distance_limits(config)
    if kind == "forward":
        return world_state.front_distance_cm >= min_safe
    if kind == "left":
        return world_state.left_distance_cm >= critical
    if kind == "right":
        return world_state.right_distance_cm >= critical
    if kind == "stop":
        return True
    raise ValueError(f"Unknown motion kind: {kind}")


def _avoidance(world_state: WorldState, critical_cm: int) -> Optional[str]:
    """Pick ``left``, ``right``, or ``None`` when both sides are blocked."""
    left_open = world_state.left_distance_cm >= critical_cm
    right_open = world_state.right_distance_cm >= critical_cm
    if left_open and right_open:
        if world_state.right_distance_cm > world_state.left_distance_cm:
            return "right"
        return "left"
    if left_open:
        return "left"
    if right_open:
        return "right"
    return None


def _run(robot_actions: RobotActions, kind: str, amount: int) -> str:
    if kind == "forward":
        robot_actions.move_forward(amount)
        return f"Moved forward {amount} cm"
    if kind == "left":
        robot_actions.turn_left(amount)
        return f"Turned left {amount} degrees"
    if kind == "right":
        robot_actions.turn_right(amount)
        return f"Turned right {amount} degrees"
    if kind == "stop":
        robot_actions.stop()
        return "Robot stopped"
    raise ValueError(f"Unknown motion kind: {kind}")
