"""Greet a newly seen cat, dog, or person before the model is asked."""

from typing import Optional

from langrover.actions.base import RobotActions
from langrover.skills.base import SkillContext
from langrover.skills.registry import SkillRegistry
from langrover.world.state import WorldState

_KIND_TO_SKILL = {
    "cat": "greet_cat",
    "dog": "greet_dog",
    "person": "greet_person",
}


def winning_kind(world_state: WorldState) -> Optional[str]:
    """First kind present, in order: cat, dog, person.

    ``people_count > 0`` counts as a person only when no cat and no dog are present.
    """
    names = {obj.name.lower() for obj in world_state.vision.objects}
    if "cat" in names:
        return "cat"
    if "dog" in names:
        return "dog"
    if "person" in names or world_state.vision.people_count > 0:
        return "person"
    return None


def greet_on_sight(
    world_state: WorldState,
    skill_registry: SkillRegistry,
    robot_actions: RobotActions,
    latched_kind: Optional[str],
) -> tuple[Optional[str], bool]:
    """Greet a new winner through the built-in skill.

    Returns ``(latch, greeted)``. The latch is a kind, not a name. The same
    winner does not greet again. A cycle with no winner clears the latch.
    """
    winner = winning_kind(world_state)
    if winner is None or winner == latched_kind:
        return winner, False

    skill_name = _KIND_TO_SKILL[winner]
    skill = next((item for item in skill_registry.get_all() if item.name == skill_name), None)
    if skill is None:
        return latched_kind, False

    print(f"[SIGHT] {skill.name}")
    result = _run_skill(robot_actions, skill, world_state)
    print(f"[SKILL] {skill.name} complete: {result}")
    return winner, True


def _run_skill(robot_actions, skill, world_state) -> str:
    begin = getattr(robot_actions, "begin_skill", None)
    end = getattr(robot_actions, "end_skill", None)
    if begin:
        begin(skill.name)
    try:
        result = skill.execute(SkillContext(world_state=world_state, robot_actions=robot_actions))
    except Exception:
        if end:
            end(False)
        raise
    if end:
        end(True)
    return result
