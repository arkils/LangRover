# World state

`WorldState` (`src/langrover/world/state.py`) is the snapshot passed to the decision cycle.

## Fields

- `front_distance_cm`, `left_distance_cm`, `right_distance_cm`: float, 0–500
- `target_visible`: bool
- `vision`: `VisionData`

`VisionData`:

- `objects`: list of `DetectedObject`
- `people_count`: int ≥ 0
- `has_faces`: bool
- `motion_detected`: bool
- `frame_quality`: float, 0–1, default 1.0

`DetectedObject`: `name`, `confidence` 0–1, and normalized `x`, `y`, `width`, `height` in 0–1.

There is no rear distance on `WorldState`.

## How a snapshot is built

`read_world_state()` in `src/langrover/world/simulator.py` is used for both simulation and hardware.

Distance:

- `USE_REAL_SENSORS=true` and `SensorArray.is_available()`: read front, left, and right from the ESP32. `None` or `0` becomes 200 cm, because the code uses `value or 200.0`. A firmware timeout is `-1.0`, which is kept. `WorldState` requires a distance ≥ 0, so `-1.0` fails validation and the cycle raises. `target_visible` is `False`. The rear reading is discarded.
- Otherwise: each distance is `random.uniform(20, 400)`, rounded to 2 decimals. `target_visible` is true about 30% of the time.

`read_world_state` reads `USE_REAL_SENSORS`, `USE_REAL_CAMERA`, `USE_REAL_VISION`, and `YOLO_MODEL` with `os.getenv` at call time. It does not read the `Config` object.

Vision, every cycle:

1. `world.simulator.get_camera()` returns `PiCamera3` when `USE_REAL_CAMERA=true` and `PiCamera3.is_available()` is true, otherwise `MockCamera`. This is not `vision.camera.get_camera`.
2. `capture_frame()` runs.
3. `get_vision_detector(use_real=USE_REAL_VISION, yolo_model=YOLO_MODEL)` returns `YOLOVisionDetector` when real vision is requested and the model loads, otherwise `MockVisionDetector`.
4. `detect(frame)` fills `VisionData`.

The camera, the detector, and the sensor array are cached in module globals after the first use. Later changes to those environment variables are ignored until the process restarts.

`vision.camera.get_camera(use_real=True)` is a second factory. The decision loop does not call it. Its default argument is `use_real=True`, and it decides "this is a Pi" by importing `RPi.GPIO`, which this package does not depend on. See [known gaps](known-gaps.md).

## Mock vision

`MockVisionDetector.detect` ignores the frame. `people_count` and the object list are rolled separately, so a `person` object does not by itself increase `people_count`, and `people_count` can be non-zero with no `person` object.

- About 50% of calls set `people_count` to 1–3 and `has_faces` true. Otherwise `has_faces` stays false.
- About 40% set `motion_detected`.
- About 60% append 1–2 objects drawn from person, dog, cat, cup, phone, bottle, chair.

Neither detector writes `frame_quality`. It stays at the default `1.0`.

## YOLO vision

`YOLOVisionDetector` loads `yolov8{n,s,m,l,x}.pt` from the `YOLO_MODEL` size name (`nano` → `n`, and so on). If `ultralytics` is missing or the model fails to load, `get_vision_detector` falls back to the mock detector.

Detections become `DetectedObject` rows with normalized box centers. `people_count` counts class name `person`. `has_faces` is true when that count is greater than zero. `motion_detected` is true when the mean pixel value is under 50 or over 200. An empty `VisionData` is returned when the model is unavailable or the frame is `None`.

## Mock camera

`MockCamera.capture_frame` returns `None`. `PiCamera3` captures 1280×720 RGB888 via `picamera2` when that package imports and the camera starts. `picamera2` is a Raspberry Pi apt package. The failure text inside `PiCamera3` says `pip install picamera2`. That hint does not match the install path in [docs/vision.md](../../docs/vision.md).
