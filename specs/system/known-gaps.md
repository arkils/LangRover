# Known gaps

These are current behavior. A later feature spec has to accept a change before code closes one of them.

- `LLM_PROVIDER=hailo` and the `HAILO_*` fields are configuration only. `get_llm` rejects `hailo`.
- `target_visible` is random in simulation and always `False` when real sensors are in use. Nothing detects a target.
- The ESP32 broadcasts all four distances as `sensor_state` about every 500 ms. The Python client ignores `sensor_state`.
- `read_world_state` turns a sensor value of `None` or `0` into 200 cm. A firmware timeout or an unread cache is `-1.0`, which is kept and then rejected by `WorldState` (`ge=0`).
- The decision loop uses `world.simulator.get_camera`. `vision.camera.get_camera` is a second factory: default `use_real=True`, and it treats a successful `import RPi.GPIO` as "this is a Pi". `PiCamera3` tells you to `pip install picamera2`. The install that works is apt, described in `docs/vision.md`.
- `./scripts/setup.sh` on a Pi tries `import ultralytics` after `pip install -e ".[dev]"`. The vision extra is not part of that install, so the import fails and the script continues.
- `ESP32_SERIAL_PORT`, `ESP32_BAUDRATE`, and `VERBOSE` are stored on `Config` and not read by the motor, sensor, or agent code. Hardware classes use `/dev/ttyACM0` and `115200`, and `get_esp32` keeps the first connection.
- `MAX_FORWARD_DISTANCE_CM` and `MAX_TURN_DEGREES` are not read. The tool clamps stay the literals 10–100 cm and 15–90 degrees.
- GPIO durations assume 10 cm/s and 90 degrees/s. `actions/gpio_actions.py` includes a manual calibration script; its results are not applied automatically.
- YOLO `motion_detected` is a brightness threshold, not a frame difference. `has_faces` is an alias of `people_count > 0` in both detectors. There is no face detector.
- `app.py` does not call `Config.validate()`.
