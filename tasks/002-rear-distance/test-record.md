# 002 rear distance — test record

- Spec: specs/features/002-rear-distance/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest -v` — 18 passed. No live model, camera, or serial port.
- `tests/test_world.py::test_rear_distance_bounds` — `rear_distance_cm` of 0 and 500 is accepted. `-0.1` and `500.1` raise `ValidationError`.
- `tests/test_world.py::test_read_world_state_ranges` — simulated snapshots set `rear_distance_cm` in 0–400, the same window the other sides use.
- `tests/test_world.py::test_real_sensors_copy_rear` — a stand-in `SensorArray` returning rear `44.4` lands on `WorldState` as `44.4`. `target_visible` stays false.
- `tests/test_world.py::test_real_sensors_zero_becomes_200_and_timeout_stays` — rear `0` becomes 200 cm, same as front `0` and left `None`. Rear `-1.0` is kept and then rejected by `WorldState`.
- `tests/test_agent.py::test_navigation_and_skill_tool_names` — the human message still lists Front, Left, and Right, and does not list Rear.

## Not run

- A live ESP32 read. The real-sensor path was exercised with a stand-in `read_all()`, not a serial port.
- A live camera or LLM call. The prompt files were not edited. The human-message check above is the prompt assertion.
