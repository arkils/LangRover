# 006 memory in the cycle — test record

- Spec: specs/features/006-memory-in-the-cycle/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest tests/test_memory_cycle.py -q` — 4 passed. A model cycle's human message contains place 0, front, left, right, and rear, a sighting as kind and place, an empty recent trace, and the line that the pose is not a measurement. The next cycle's message includes `move_forward`, and that sense opens place 1 with a `commanded` link. A cat in view records `greet_cat`, makes no model call, leaves one place, and creates no room file. A blocked forward is recorded as the replacement `turn_right` of 45 degrees, and the model is still called once.
- `./venv/bin/python -m pytest -q` — 61 passed, including the greet-on-sight tests. Those still see the inner motion calls when the cycle wraps them.

## Not run

- No live LLM, camera, or serial port. The model is a stand-in that returns one tool call.
- Real-sensor file write was covered by the sketch tests with `real_sensors=True` and a temp path. This cycle test checks that simulation does not create the file.
