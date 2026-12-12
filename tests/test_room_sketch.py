"""Room sketch places and links. No live model, camera, or serial port."""

import json

from langrover.memory.sketch import RoomMemory, load_memory, save_memory
from langrover.world.state import WorldState


def _state(front, left, right, rear, objects=()):
    from langrover.world.state import DetectedObject, VisionData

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
            ]
        ),
    )


def test_place_zero_exists_before_any_move():
    room = RoomMemory()
    assert len(room.places) == 1
    assert room.places[0].id == 0
    assert room.places[0].heading_deg == 0
    assert room.places[0].pose == "guessed"


def test_second_sense_updates_the_same_place():
    room = RoomMemory()
    room.sense(_state(10, 20, 30, 40))
    room.sense(_state(11, 21, 31, 41))
    assert len(room.places) == 1
    assert room.links == []
    place = room.places[0]
    assert place.front_distance_cm == 11
    assert place.left_distance_cm == 21
    assert place.right_distance_cm == 31
    assert place.rear_distance_cm == 41


def test_sense_after_a_move_adds_a_place_and_a_commanded_link():
    room = RoomMemory()
    room.sense(_state(10, 20, 30, 40))
    room.record_command("move_forward", {"distance_cm": 30})
    room.sense(_state(50, 60, 70, 80))
    assert [place.id for place in room.places] == [0, 1]
    assert room.places[1].front_distance_cm == 50
    assert room.places[1].rear_distance_cm == 80
    assert room.places[1].heading_deg == 0
    link = room.links[0]
    assert link.from_place == 0
    assert link.to_place == 1
    assert link.command == "move_forward"
    assert link.arguments == {"distance_cm": 30}
    assert link.label == "commanded"


def test_stop_and_greet_do_not_open_a_place():
    room = RoomMemory()
    room.sense(_state(10, 20, 30, 40))
    room.record_command("stop")
    room.record_command("greet_cat")
    room.sense(_state(12, 22, 32, 42))
    assert len(room.places) == 1
    assert room.links == []


def test_nearby_guesses_stay_separate_places():
    room = RoomMemory()
    room.sense(_state(100, 100, 100, 100))
    room.record_command("move_forward", {"distance_cm": 10})
    room.sense(_state(100, 100, 100, 100))
    room.record_command("move_forward", {"distance_cm": 10})
    room.sense(_state(100, 100, 100, 100))
    assert [place.id for place in room.places] == [0, 1, 2]
    assert abs(room.places[2].x_cm - room.places[1].x_cm) == 10

    room.record_command("turn_left", {"degrees": 180})
    room.sense(_state(100, 100, 100, 100))
    room.record_command("move_forward", {"distance_cm": 20})
    room.sense(_state(90, 90, 90, 90))
    assert room.places[-1].id == 4
    assert room.places[-1].id != 0
    assert abs(room.places[-1].x_cm - room.places[0].x_cm) < 1


def test_each_place_stores_four_distances():
    room = RoomMemory()
    room.sense(_state(1, 2, 3, 4))
    room.record_command("turn_right", {"degrees": 90})
    room.sense(_state(5, 6, 7, 8))
    for place, expected in ((room.places[0], (1, 2, 3, 4)), (room.places[1], (5, 6, 7, 8))):
        assert (
            place.front_distance_cm,
            place.left_distance_cm,
            place.right_distance_cm,
            place.rear_distance_cm,
        ) == expected


def test_real_sensors_load_and_save_one_file(tmp_path):
    path = tmp_path / "room.json"
    room = RoomMemory()
    room.sense(_state(10, 20, 30, 40))
    room.record_command("move_forward", {"distance_cm": 15})
    save_memory(room, path, real_sensors=True)
    loaded = load_memory(path, real_sensors=True)
    loaded.sense(_state(50, 60, 70, 80))
    assert [place.id for place in loaded.places] == [0, 1]
    assert loaded.links[0].label == "commanded"
    assert loaded.places[1].rear_distance_cm == 80
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert set(saved) >= {"places", "links", "sightings", "trace", "pending"}


def test_simulation_does_not_touch_the_room_file(tmp_path):
    path = tmp_path / "room.json"
    path.write_text('{"places": [{"id": 7}]}', encoding="utf-8")
    loaded = load_memory(path, real_sensors=False)
    assert loaded.places[0].id == 0
    save_memory(loaded, path, real_sensors=False)
    assert path.read_text(encoding="utf-8") == '{"places": [{"id": 7}]}'
