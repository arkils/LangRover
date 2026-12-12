# 004 sightings — test record

- Spec: specs/features/004-sightings/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest tests/test_sightings.py -q` — 5 passed. One dog in view stores one row at place 0. A second sense updates confidence and `last_seen` and does not add a row. A dog after a move is a second row at place 1. `people_count` of 3 plus a cup stores only the cup. A simulated save does not create the room file.
- Sighting rows have `kind`, `place_id`, `confidence`, and `last_seen`. No name field.

## Not run

- No live LLM, camera, or serial port.
- Greeting skill motions were not changed. `009` still greets on sight through those same skills.
