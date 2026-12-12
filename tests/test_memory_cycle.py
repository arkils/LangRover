"""Memory inside the decision cycle. No live model, camera, or serial port."""

import pytest

from langrover.app import run_cycle
from langrover.memory.sketch import RoomMemory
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


class _LLM:
    def __init__(self, name="stop", args=None):
        self.calls = 0
        self.messages = None
        self.name = name
        self.args = {} if args is None else args

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.calls += 1
        self.messages = messages
        return type("Response", (), {"tool_calls": [{"name": self.name, "args": self.args}], "content": ""})()


def _state(front=100, left=100, right=100, rear=80, objects=(), people=0):
    return WorldState(
        front_distance_cm=front,
        left_distance_cm=left,
        right_distance_cm=right,
        rear_distance_cm=rear,
        target_visible=False,
        vision=VisionData(
            objects=[
                DetectedObject(name=name, confidence=confidence, x=0.5, y=0.5, width=0.2, height=0.2)
                for name, confidence in objects
            ],
            people_count=people,
        ),
    )


def _agent(registry, actions, llm):
    return {"llm": llm, "robot_actions": actions, "skill_registry": registry}


def test_model_cycle_summary_has_place_distances_sighting_and_trace(registry):
    room = RoomMemory()
    llm = _LLM()
    state = _state(objects=[("cup", 0.8)])
    run_cycle(_agent(registry, _Moves(), llm), state, None, memory=room)
    assert llm.calls == 1
    text = llm.messages[1].content
    assert "Place 0" in text
    assert "front 100" in text
    assert "left 100" in text
    assert "right 100" in text
    assert "rear 80" in text
    assert "a cup at place 0" in text
    assert "Recent commands: none" in text
    assert "not measurements" in text


def test_next_cycle_trace_includes_the_command_and_a_move_opens_a_place(registry):
    room = RoomMemory()
    actions = _Moves()
    first = _LLM(name="move_forward", args={"distance_cm": 30})
    agent = _agent(registry, actions, first)
    run_cycle(agent, _state(), None, memory=room)
    assert room.trace[-1].command == "move_forward"
    assert room.trace[-1].success is True
    assert len(room.places) == 1

    second = _LLM()
    agent["llm"] = second
    run_cycle(agent, _state(front=90, rear=70), None, memory=room)
    assert second.calls == 1
    assert "move_forward" in second.messages[1].content
    assert [place.id for place in room.places] == [0, 1]
    assert room.places[1].rear_distance_cm == 70
    assert room.links[0].label == "commanded"


def test_greet_cycle_records_the_skill_and_skips_the_model(registry, tmp_path):
    room = RoomMemory()
    llm = _LLM()
    path = tmp_path / "room.json"
    latch = run_cycle(
        _agent(registry, _Moves(), llm),
        _state(objects=[("cat", 0.9), ("dog", 0.4)]),
        None,
        memory=room,
        real_sensors=False,
        room_path=path,
    )
    assert latch == "cat"
    assert llm.calls == 0
    assert room.trace[-1].command == "greet_cat"
    assert len(room.places) == 1
    assert not path.exists()


def test_distance_check_still_replaces_a_blocked_forward(registry):
    room = RoomMemory()
    llm = _LLM(name="move_forward", args={"distance_cm": 30})
    run_cycle(
        _agent(registry, _Moves(), llm),
        _state(front=10, left=40, right=80),
        None,
        memory=room,
    )
    assert llm.calls == 1
    assert room.trace[-1].command == "turn_right"
    assert room.trace[-1].arguments == {"degrees": 45}
