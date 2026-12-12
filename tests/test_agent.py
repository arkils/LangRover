"""Navigation tools, the human prompt, and the distance check. No live LLM."""

import pytest

from langrover.actions.cli_actions import CLIRobotActions
from langrover.actions.motion_check import drive
from langrover.brain.agent import (
    _build_human_prompt,
    _build_navigation_tools,
    _execute_text_fallback,
    decide_and_act,
)
from langrover.brain.prompts import system_prompt
from langrover.config import Config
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
    state = WorldState(
        front_distance_cm=150,
        left_distance_cm=100,
        right_distance_cm=100,
        rear_distance_cm=80,
        target_visible=False,
    )
    nav_tools = _build_navigation_tools(actions, state)
    assert {tool.name for tool in nav_tools} == {"move_forward", "turn_left", "turn_right", "stop"}

    prompt = _build_human_prompt(state, registry)
    assert "Front" in prompt and "150" in prompt
    assert "Left" in prompt and "Right" in prompt
    assert "Rear" not in prompt

    skill_tools = registry.to_langchain_tools(
        SkillContext(world_state=state, robot_actions=actions)
    )
    assert {tool.name for tool in skill_tools} >= {"greet_cat", "greet_dog", "greet_person"}


def test_navigation_tool_clamps():
    state = WorldState(
        front_distance_cm=150,
        left_distance_cm=100,
        right_distance_cm=100,
        rear_distance_cm=80,
        target_visible=False,
    )
    tools = {tool.name: tool for tool in _build_navigation_tools(CLIRobotActions(), state)}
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
        rear_distance_cm=180.0,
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
        rear_distance_cm=100.0,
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
        rear_distance_cm=100.0,
        target_visible=False,
    )
    assert _build_human_prompt(empty, registry)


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


def test_blocked_forward_turns_toward_the_more_open_side():
    actions = _Moves()
    tools = {tool.name: tool for tool in _build_navigation_tools(actions, _state(10, 40, 80))}
    tools["move_forward"].invoke({"distance_cm": 30})
    assert actions.calls == [("right", 45)]


def test_equal_open_sides_turn_left_and_both_blocked_stops():
    equal = _Moves()
    drive(_state(10, 40, 40), equal, "forward", 30)
    assert equal.calls == [("left", 45)]

    blocked = _Moves()
    drive(_state(10, 10, 10), blocked, "forward", 30)
    assert blocked.calls == [("stop", None)]


def test_blocked_turn_uses_the_same_replacement():
    actions = _Moves()
    tools = {tool.name: tool for tool in _build_navigation_tools(actions, _state(100, 10, 80))}
    tools["turn_left"].invoke({"degrees": 30})
    assert actions.calls == [("right", 45)]


def test_clear_turn_is_not_overridden_when_the_other_side_is_more_open():
    actions = _Moves()
    tools = {tool.name: tool for tool in _build_navigation_tools(actions, _state(100, 50, 200))}
    tools["turn_left"].invoke({"degrees": 30})
    assert actions.calls == [("left", 30)]


def test_stored_200_cm_looks_open():
    actions = _Moves()
    drive(_state(200, 200, 200), actions, "forward", 30)
    assert actions.calls == [("forward", 30)]


def test_unparsed_text_moves_forward_only_when_the_front_is_clear():
    clear = _Moves()
    _execute_text_fallback("I am unsure", clear, _state(100, 40, 80))
    assert clear.calls == [("forward", 30)]

    blocked = _Moves()
    _execute_text_fallback("I am unsure", blocked, _state(10, 40, 80))
    assert blocked.calls == [("right", 45)]


def test_prompt_quotes_the_same_distances_the_check_uses():
    text = system_prompt()
    assert "front_distance_cm < 30 cm" in text
    assert "distance < 25 cm" in text

    cfg = Config(MIN_SAFE_DISTANCE_CM=40, CRITICAL_DISTANCE_CM=12)
    custom = system_prompt(cfg)
    assert "front_distance_cm < 40 cm" in custom
    assert "distance < 12 cm" in custom

    actions = _Moves()
    drive(_state(35, 20, 100), actions, "forward", 30, cfg)
    assert actions.calls == [("right", 45)]


def test_decide_and_act_makes_one_model_call(registry):
    class _FakeLLM:
        def __init__(self):
            self.calls = 0
            self.messages = None

        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            self.calls += 1
            self.messages = messages
            return type("Response", (), {"tool_calls": [{"name": "stop", "args": {}}], "content": ""})()

    llm = _FakeLLM()
    actions = _Moves()
    decide_and_act(
        {"llm": llm, "robot_actions": actions, "skill_registry": registry},
        _state(100, 100, 100),
    )
    assert llm.calls == 1
    assert "front_distance_cm < 30 cm" in llm.messages[0].content
    assert "distance < 25 cm" in llm.messages[0].content
    assert actions.calls == [("stop", None)]
