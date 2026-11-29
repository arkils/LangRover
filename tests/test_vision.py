"""Mock vision detector. Does not load YOLO weights."""

from langrover.vision.vision import get_vision_detector


def test_mock_detector_shape():
    detector = get_vision_detector(use_real=False)
    for _ in range(3):
        vision_data = detector.detect()
        assert hasattr(vision_data, "objects")
        assert hasattr(vision_data, "people_count")
        assert isinstance(vision_data.motion_detected, bool)
