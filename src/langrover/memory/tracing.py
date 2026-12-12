"""Record the motions and skills that actually ran, for the room trace."""

from typing import Any, Optional

from langrover.actions.base import RobotActions


class TracingActions:
    """Delegates to the real actions and keeps the calls that should be remembered.

    Motions inside a skill are not stored as their own moves. The skill name is
    one command. A greet therefore does not arm a new place.
    """

    def __init__(self, inner: RobotActions) -> None:
        self.inner = inner
        self.events: list[tuple[str, dict[str, Any], bool]] = []
        self._skill: Optional[str] = None

    def begin_skill(self, name: str) -> None:
        self._skill = name

    def end_skill(self, success: bool = True) -> None:
        if self._skill is not None:
            self.events.append((self._skill, {}, success))
            self._skill = None

    def move_forward(self, distance_cm: int) -> None:
        self._call("move_forward", {"distance_cm": distance_cm}, self.inner.move_forward, distance_cm)

    def turn_left(self, degrees: int) -> None:
        self._call("turn_left", {"degrees": degrees}, self.inner.turn_left, degrees)

    def turn_right(self, degrees: int) -> None:
        self._call("turn_right", {"degrees": degrees}, self.inner.turn_right, degrees)

    def stop(self) -> None:
        self._call("stop", {}, self.inner.stop)

    def _call(self, name: str, arguments: dict[str, Any], method, *args) -> None:
        try:
            method(*args)
        except Exception:
            if self._skill is None:
                self.events.append((name, arguments, False))
            raise
        else:
            if self._skill is None:
                self.events.append((name, arguments, True))
