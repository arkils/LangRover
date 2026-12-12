"""Greet-on-sight order and latch. No live model, camera, or serial port."""

import pytest

from langrover.app import run_cycle
from langrover.skills import SkillRegistry, get_default_skills
from langrover.world.state import DetectedObject, VisionData, WorldState


@pytest.fixture
def registry():
    reg = SkillRegistry()
    for skill in get_default_skills():
        reg.register(skill)
    return reg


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


class _FakeLLM:
    def __init__(self):
        self.calls = 0

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.calls += 1
        return type("Response", (), {"tool_calls": [{"name": "stop", "args": {}}], "content": ""})()


def _state(names, people=0, front=100, left=100, right=100):
    return WorldState(
        front_distance_cm=front,
        left_distance_cm=left,
        right_distance_cm=right,
        rear_distance_cm=100,
        target_visible=False,
        vision=VisionData(
            objects=[
                DetectedObject(name=name, confidence=0.9, x=0.5, y=0.5, width=0.2, height=0.2)
                for name in names
            ],
            people_count=people,
        ),
    )


def _agent(registry, actions, llm):
    return {"llm": llm, "robot_actions": actions, "skill_registry": registry}


def test_cat_outranks_dog_and_person_and_skips_the_model(registry):
    actions = _Moves()
    llm = _FakeLLM()
    latch = run_cycle(_agent(registry, actions, llm), _state(["dog", "person", "cat"]), None)
    assert latch == "cat"
    assert llm.calls == 0
    assert actions.calls == [("left", 20), ("right", 40), ("left", 20)]


def test_dog_outranks_person(registry):
    actions = _Moves()
    llm = _FakeLLM()
    latch = run_cycle(_agent(registry, actions, llm), _state(["person", "dog"], people=2), None)
    assert latch == "dog"
    assert llm.calls == 0
    assert actions.calls == [("forward", 10), ("stop", None)]


def test_person_object_or_people_count_greets(registry):
    actions = _Moves()
    llm = _FakeLLM()
    latch = run_cycle(_agent(registry, actions, llm), _state(["person"]), None)
    assert latch == "person"
    assert llm.calls == 0
    assert actions.calls[0] == ("stop", None)

    actions = _Moves()
    llm = _FakeLLM()
    latch = run_cycle(_agent(registry, actions, llm), _state([], people=1), None)
    assert latch == "person"
    assert llm.calls == 0
    assert actions.calls[0] == ("stop", None)


def test_same_winner_asks_the_model_and_does_not_greet_again(registry):
    actions = _Moves()
    llm = _FakeLLM()
    agent = _agent(registry, actions, llm)
    latch = run_cycle(agent, _state(["cat"]), None)
    assert llm.calls == 0

    actions.calls.clear()
    latch = run_cycle(agent, _state(["cat", "dog"]), latch)
    assert latch == "cat"
    assert llm.calls == 1
    assert actions.calls == [("stop", None)]


def test_one_absent_cycle_clears_the_latch(registry):
    actions = _Moves()
    llm = _FakeLLM()
    agent = _agent(registry, actions, llm)
    latch = run_cycle(agent, _state(["dog"]), None)
    latch = run_cycle(agent, _state([]), latch)
    assert latch is None
    assert llm.calls == 1

    actions.calls.clear()
    llm.calls = 0
    latch = run_cycle(agent, _state(["dog"]), latch)
    assert latch == "dog"
    assert llm.calls == 0
    assert actions.calls == [("forward", 10), ("stop", None)]


def test_cat_arriving_while_a_person_is_latched_is_greeted(registry):
    actions = _Moves()
    llm = _FakeLLM()
    agent = _agent(registry, actions, llm)
    latch = run_cycle(agent, _state(["person"]), None)
    actions.calls.clear()
    latch = run_cycle(agent, _state(["person", "cat"]), latch)
    assert latch == "cat"
    assert llm.calls == 0
    assert actions.calls == [("left", 20), ("right", 40), ("left", 20)]


def test_sight_greet_uses_the_distance_check(registry):
    actions = _Moves()
    llm = _FakeLLM()
    latch = run_cycle(
        _agent(registry, actions, llm),
        _state(["dog"], front=10, left=80, right=80),
        None,
    )
    assert latch == "dog"
    assert llm.calls == 0
    assert actions.calls == [("stop", None)]
