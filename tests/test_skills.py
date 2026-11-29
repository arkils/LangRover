"""Skill registry, triggers, and built-in execution."""

import pytest

from langrover.actions.cli_actions import CLIRobotActions
from langrover.skills import SkillRegistry, get_default_skills
from langrover.skills.base import SkillContext
from langrover.skills.builtin import CatGreetingSkill, DogGreetingSkill, PersonGreetingSkill
from langrover.world.state import DetectedObject, VisionData, WorldState


@pytest.fixture
def registry():
    reg = SkillRegistry()
    for skill in get_default_skills():
        reg.register(skill)
    return reg


def test_default_skills_and_triggers(registry):
    names = {skill.name for skill in registry.get_all()}
    assert names == {"greet_person", "greet_cat", "greet_dog"}

    triggered = registry.get_triggered_skills(["cat", "cup"])
    assert any(skill.name == "greet_cat" for skill in triggered)

    unrelated = registry.get_triggered_skills(["bottle", "chair"])
    assert not any(skill.name == "greet_cat" for skill in unrelated)


def test_builtin_skills_return_text():
    state = WorldState(
        front_distance_cm=100,
        left_distance_cm=100,
        right_distance_cm=100,
        target_visible=False,
        vision=VisionData(
            objects=[DetectedObject(name="cat", confidence=0.9, x=0.5, y=0.5, width=0.2, height=0.2)]
        ),
    )
    ctx = SkillContext(world_state=state, robot_actions=CLIRobotActions())
    for skill in (CatGreetingSkill(), DogGreetingSkill(), PersonGreetingSkill()):
        result = skill.execute(ctx)
        assert isinstance(result, str) and result


def test_duplicate_registration_raises():
    registry = SkillRegistry()
    registry.register(CatGreetingSkill())
    with pytest.raises(ValueError):
        registry.register(CatGreetingSkill())
