"""Skill registry, triggers, and built-in execution."""

import io
from contextlib import redirect_stdout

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
        rear_distance_cm=100,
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


class _Moves:
    def __init__(self):
        self.calls = []

    def move_forward(self, distance_cm):
        self.calls.append(("forward", distance_cm))

    def turn_left(self, degrees):
        self.calls.append(("left", degrees))

    def turn_right(self, degrees):
        self.calls.append(("right", degrees))

    def stop(self):
        self.calls.append(("stop", None))


def _state(front, left, right):
    return WorldState(
        front_distance_cm=front,
        left_distance_cm=left,
        right_distance_cm=right,
        rear_distance_cm=100,
        target_visible=False,
    )


def _run(skill, state):
    actions = _Moves()
    buf = io.StringIO()
    with redirect_stdout(buf):
        skill.execute(SkillContext(world_state=state, robot_actions=actions))
    return actions.calls, buf.getvalue()


def test_clear_greetings_keep_their_steps():
    dog_calls, dog_text = _run(DogGreetingSkill(), _state(100, 100, 100))
    assert "Hello, dog" in dog_text
    assert dog_calls == [("forward", 10), ("stop", None)]

    cat_calls, _ = _run(CatGreetingSkill(), _state(100, 100, 100))
    assert cat_calls == [("left", 20), ("right", 40), ("left", 20)]


def test_blocked_dog_bow_prints_hello_and_stops():
    calls, text = _run(DogGreetingSkill(), _state(10, 80, 80))
    assert "Hello, dog" in text
    assert calls == [("stop", None)]


def test_wiggle_stops_at_the_first_blocked_step():
    calls, text = _run(CatGreetingSkill(), _state(100, 80, 10))
    assert "Hello, cat" in text
    assert calls == [("left", 20), ("stop", None)]
