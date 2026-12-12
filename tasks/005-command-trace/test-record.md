# 005 command trace — test record

- Spec: specs/features/005-command-trace/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest tests/test_command_trace.py -q` — 5 passed. A command is on the trace with its success flag. After more than five entries the oldest drops. A failed `turn_left` does not open a place. `greet_dog` on the trace does not change sightings and does not open a place. A simulated save does not write the room file.

## Not run

- No live LLM, camera, or serial port.
- The success flag is whether the action call returned. `GPIORobotActions` does not return the ESP32 ack, so the trace does not yet show a rejected serial send. That path was not bench-run.
