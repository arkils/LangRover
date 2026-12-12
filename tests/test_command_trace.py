"""Capped command trace. No live model or serial port."""

from langrover.memory.sketch import TRACE_CAP, RoomMemory, save_memory
from langrover.world.state import WorldState


def _state():
    return WorldState(
        front_distance_cm=100,
        left_distance_cm=100,
        right_distance_cm=100,
        rear_distance_cm=100,
        target_visible=False,
    )


def test_a_command_is_visible_for_the_next_cycle():
    room = RoomMemory()
    room.record_command("move_forward", {"distance_cm": 30}, success=True)
    assert room.trace[-1].command == "move_forward"
    assert room.trace[-1].arguments == {"distance_cm": 30}
    assert room.trace[-1].success is True


def test_trace_drops_the_oldest_past_the_cap():
    room = RoomMemory()
    for index in range(TRACE_CAP + 2):
        room.record_command("stop", {}, success=True)
        room.trace[-1].arguments = {"n": index}
    assert len(room.trace) == TRACE_CAP
    assert room.trace[0].arguments == {"n": 2}
    assert room.trace[-1].arguments == {"n": TRACE_CAP + 1}


def test_an_entry_shows_failure():
    room = RoomMemory()
    room.record_command("turn_left", {"degrees": 45}, success=False)
    assert room.trace[-1].success is False
    room.sense(_state())
    assert len(room.places) == 1


def test_a_greet_on_the_trace_does_not_change_sightings():
    room = RoomMemory()
    room.sense(_state())
    before = list(room.sightings)
    room.record_command("greet_dog", {}, success=True)
    assert room.sightings == before
    assert room.trace[-1].command == "greet_dog"
    room.sense(_state())
    assert len(room.places) == 1


def test_simulation_does_not_write_the_room_file(tmp_path):
    path = tmp_path / "room.json"
    room = RoomMemory()
    room.record_command("stop", {}, success=True)
    save_memory(room, path, real_sensors=False)
    assert not path.exists()
