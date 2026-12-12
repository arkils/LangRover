"""Sighting rows: kind and place. No live model or camera."""

from langrover.memory.sketch import RoomMemory, save_memory
from langrover.world.state import DetectedObject, VisionData, WorldState


def _state(objects, people=0):
    return WorldState(
        front_distance_cm=100,
        left_distance_cm=100,
        right_distance_cm=100,
        rear_distance_cm=100,
        target_visible=False,
        vision=VisionData(
            objects=[
                DetectedObject(name=name, confidence=confidence, x=0.5, y=0.5, width=0.2, height=0.2)
                for name, confidence in objects
            ],
            people_count=people,
        ),
    )


def test_a_dog_at_the_current_place_is_one_row():
    room = RoomMemory()
    room.sense(_state([("dog", 0.8)]))
    assert len(room.sightings) == 1
    row = room.sightings[0]
    assert row.kind == "dog"
    assert row.place_id == 0
    assert not hasattr(row, "name") or "name" not in row.__dict__


def test_seeing_the_dog_again_updates_the_same_row():
    room = RoomMemory()
    room.sense(_state([("dog", 0.4)]), now=1)
    room.sense(_state([("dog", 0.9)]), now=2)
    assert len(room.sightings) == 1
    assert room.sightings[0].confidence == 0.9
    assert room.sightings[0].last_seen == 2


def test_a_dog_at_a_later_place_is_a_different_row():
    room = RoomMemory()
    room.sense(_state([("dog", 0.5)]), now=1)
    room.record_command("move_forward", {"distance_cm": 20})
    room.sense(_state([("dog", 0.6)]), now=2)
    assert [(row.kind, row.place_id) for row in room.sightings] == [("dog", 0), ("dog", 1)]


def test_people_count_alone_does_not_invent_a_person_row():
    room = RoomMemory()
    room.sense(_state([("cup", 0.7)], people=3), now=1)
    assert [row.kind for row in room.sightings] == ["cup"]


def test_simulation_does_not_write_the_room_file(tmp_path):
    path = tmp_path / "room.json"
    room = RoomMemory()
    room.sense(_state([("dog", 0.5)]))
    save_memory(room, path, real_sensors=False)
    assert not path.exists()
