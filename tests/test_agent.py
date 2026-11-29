"""Navigation tools and the human prompt. No LLM call."""

import pytest

from langrover.actions.cli_actions import CLIRobotActions
from langrover.brain.agent import _build_human_prompt, _build_navigation_tools
from langrover.skills import SkillRegistry, get_default_skills
from langrover.skills.base import SkillContext
from langrover.world.state import DetectedObject, VisionData, WorldState


@pytest.fixture
def registry():
    reg = SkillRegistry()
    for skill in get_default_skills():
        reg.register(skill)
    return reg


def test_navigation_and_skill_tool_names(registry):
    actions = CLIRobotActions()
    nav_tools = _build_navigation_tools(actions)
    assert {tool.name for tool in nav_tools} == {"move_forward", "turn_left", "turn_right", "stop"}

    state = WorldState(
        front_distance_cm=150,
        left_distance_cm=100,
        right_distance_cm=100,
        target_visible=False,
    )
    prompt = _build_human_prompt(state, registry)
    assert "Front" in prompt and "150" in prompt

    skill_tools = registry.to_langchain_tools(
        SkillContext(world_state=state, robot_actions=actions)
    )
    assert {tool.name for tool in skill_tools} >= {"greet_cat", "greet_dog", "greet_person"}


def test_navigation_tool_clamps():
    tools = {tool.name: tool for tool in _build_navigation_tools(CLIRobotActions())}
    assert "10" in tools["move_forward"].invoke({"distance_cm": 5})
    assert "100" in tools["move_forward"].invoke({"distance_cm": 500})
    assert "15" in tools["turn_left"].invoke({"degrees": 1})
    assert "90" in tools["turn_right"].invoke({"degrees": 999})
    assert isinstance(tools["stop"].invoke({}), str)


def test_human_prompt_skill_hints(registry):
    cat = WorldState(
        front_distance_cm=25.0,
        left_distance_cm=60.0,
        right_distance_cm=200.0,
        target_visible=False,
        vision=VisionData(
            objects=[DetectedObject(name="cat", confidence=0.88, x=0.5, y=0.5, width=0.1, height=0.1)],
            people_count=0,
        ),
    )
    prompt = _build_human_prompt(cat, registry)
    assert "25" in prompt
    assert "60" in prompt
    assert "cat" in prompt.lower()
    assert "greet_cat" in prompt

    person = WorldState(
        front_distance_cm=100.0,
        left_distance_cm=100.0,
        right_distance_cm=100.0,
        target_visible=False,
        vision=VisionData(
            objects=[
                DetectedObject(name="person", confidence=0.99, x=0.5, y=0.5, width=0.3, height=0.6)
            ],
            people_count=1,
        ),
    )
    assert "greet_person" in _build_human_prompt(person, registry)

    empty = WorldState(
        front_distance_cm=100.0,
        left_distance_cm=100.0,
        right_distance_cm=100.0,
        target_visible=False,
    )
    assert _build_human_prompt(empty, registry)
