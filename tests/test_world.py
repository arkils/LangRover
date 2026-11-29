"""WorldState model and simulated sensor snapshots."""

from langrover.world.simulator import read_world_state
from langrover.world.state import DetectedObject, VisionData, WorldState


def test_read_world_state_ranges():
    for _ in range(3):
        state = read_world_state()
        assert isinstance(state, WorldState)
        assert 0 <= state.front_distance_cm <= 400
        assert 0 <= state.left_distance_cm <= 400
        assert 0 <= state.right_distance_cm <= 400
        assert isinstance(state.target_visible, bool)


def test_read_world_state_stress():
    for _ in range(20):
        state = read_world_state()
        assert isinstance(state.front_distance_cm, (int, float))
        assert isinstance(state.left_distance_cm, (int, float))
        assert isinstance(state.right_distance_cm, (int, float))


def test_world_state_defaults_and_string():
    state = WorldState(
        front_distance_cm=50.0,
        left_distance_cm=80.0,
        right_distance_cm=120.0,
        target_visible=False,
    )
    assert state.front_distance_cm == 50.0
    assert state.vision.objects == []

    full = WorldState(
        front_distance_cm=30.0,
        left_distance_cm=40.0,
        right_distance_cm=50.0,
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
    assert "30" in rendered
