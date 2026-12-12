"""WorldState model and simulated sensor snapshots."""

import pytest
from pydantic import ValidationError

from langrover.world.simulator import read_world_state
from langrover.world.state import DetectedObject, VisionData, WorldState


class _FakeSensors:
    def __init__(self, distances):
        self._distances = distances

    def is_available(self):
        return True

    def read_all(self):
        return self._distances


def test_read_world_state_ranges():
    for _ in range(3):
        state = read_world_state()
        assert isinstance(state, WorldState)
        assert 0 <= state.front_distance_cm <= 400
        assert 0 <= state.left_distance_cm <= 400
        assert 0 <= state.right_distance_cm <= 400
        assert 0 <= state.rear_distance_cm <= 400
        assert isinstance(state.target_visible, bool)


def test_read_world_state_stress():
    for _ in range(20):
        state = read_world_state()
        assert isinstance(state.front_distance_cm, (int, float))
        assert isinstance(state.left_distance_cm, (int, float))
        assert isinstance(state.right_distance_cm, (int, float))
        assert isinstance(state.rear_distance_cm, (int, float))


def test_rear_distance_bounds():
    WorldState(
        front_distance_cm=0,
        left_distance_cm=0,
        right_distance_cm=500,
        rear_distance_cm=0,
        target_visible=False,
    )
    WorldState(
        front_distance_cm=500,
        left_distance_cm=500,
        right_distance_cm=0,
        rear_distance_cm=500,
        target_visible=False,
    )
    with pytest.raises(ValidationError):
        WorldState(
            front_distance_cm=10,
            left_distance_cm=10,
            right_distance_cm=10,
            rear_distance_cm=-0.1,
            target_visible=False,
        )
    with pytest.raises(ValidationError):
        WorldState(
            front_distance_cm=10,
            left_distance_cm=10,
            right_distance_cm=10,
            rear_distance_cm=500.1,
            target_visible=False,
        )


def test_real_sensors_copy_rear(monkeypatch):
    monkeypatch.setattr(
        "langrover.world.simulator.get_sensors",
        lambda: _FakeSensors({"front": 11.1, "left": 22.2, "right": 33.3, "rear": 44.4}),
    )
    state = read_world_state()
    assert state.front_distance_cm == 11.1
    assert state.left_distance_cm == 22.2
    assert state.right_distance_cm == 33.3
    assert state.rear_distance_cm == 44.4
    assert state.target_visible is False


def test_real_sensors_zero_becomes_200_and_timeout_stays(monkeypatch):
    monkeypatch.setattr(
        "langrover.world.simulator.get_sensors",
        lambda: _FakeSensors({"front": 0, "left": None, "right": 15.0, "rear": 0}),
    )
    state = read_world_state()
    assert state.front_distance_cm == 200.0
    assert state.left_distance_cm == 200.0
    assert state.right_distance_cm == 15.0
    assert state.rear_distance_cm == 200.0

    monkeypatch.setattr(
        "langrover.world.simulator.get_sensors",
        lambda: _FakeSensors({"front": 10.0, "left": 20.0, "right": 30.0, "rear": -1.0}),
    )
    with pytest.raises(ValidationError):
        read_world_state()


def test_world_state_defaults_and_string():
    state = WorldState(
        front_distance_cm=50.0,
        left_distance_cm=80.0,
        right_distance_cm=120.0,
        rear_distance_cm=90.0,
        target_visible=False,
    )
    assert state.front_distance_cm == 50.0
    assert state.rear_distance_cm == 90.0
    assert state.vision.objects == []

    full = WorldState(
        front_distance_cm=30.0,
        left_distance_cm=40.0,
        right_distance_cm=50.0,
        rear_distance_cm=60.0,
        target_visible=True,
        vision=VisionData(
            objects=[
                DetectedObject(name="cat", confidence=0.95, x=0.5, y=0.5, width=0.1, height=0.1),
                DetectedObject(name="dog", confidence=0.80, x=0.3, y=0.4, width=0.2, height=0.2),
            ],
            people_count=1,
            has_faces=True,
            motion_detected=True,
            frame_quality=0.9,
        ),
    )
    assert full.vision.people_count == 1
    assert full.vision.objects[0].name == "cat"
    assert 0.0 <= full.vision.objects[0].confidence <= 1.0
    rendered = str(full)
    assert "Front:" in rendered
    assert "Rear:" in rendered
    assert "30" in rendered
    assert "60" in rendered
