# 003 room sketch — test record

- Spec: specs/features/003-room-sketch/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest tests/test_room_sketch.py -q` — 8 passed. Place 0 exists before any move. A second sense updates that place and stores all four distances. A sense after `move_forward` adds a place and a `commanded` link. `stop` and `greet_cat` do not open a place. Two 10 cm forwards stay separate places. A 180 degree turn and a forward step returns near the origin as a new place. `turn_right` then sense stores four distances on both places. With real sensors on, one JSON file round-trips and includes `places`, `links`, `sightings`, `trace`, and `pending`. With real sensors off, a planted file is not loaded and is not overwritten.

## Not run

- No live LLM, camera, or serial port. Pytest is simulation only.
- The pose axes (heading 0 faces +x, left turn adds degrees) are the guess written in `specs/system/room-sketch.md`. They were not measured on the rover.
