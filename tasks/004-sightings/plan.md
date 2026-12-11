# 004 sightings

- Spec: specs/features/004-sightings/spec.md
- Decision: planning/decisions/007-sighting-is-kind-and-place.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Depends on `003-room-sketch`. This file is the queue.

## Steps

1. Add a sightings section on the same JSON document as the sketch.
2. On each sense, upsert one row per detector class at the current place. A new place gets its own rows.
3. Keep the stored wording to kind and place. Do not add names or a greeted flag.
4. Leave the greeting skills and the prompt unchanged.
5. Test with scripted `VisionData`. No live model or camera. Assert simulation does not create the file.
6. Update the sketch system spec. In the same change, add sightings to the sketch description in `README.md`. Do not describe names or identity there.
7. Fill `test-record.md` before calling the task done.

## Files

- The memory module added in `003-room-sketch`
- `tests/` for sightings
- The sketch system spec
- `README.md` — the sketch description gains sightings

## Risks

- Mock vision rolls random classes. A long simulated run will fill the in-memory sketch with kinds that were never in a room. That is acceptable because simulation does not save the file.
- `people_count` can be set without a `person` object. Store classes from the object list. Do not invent a person row from `people_count` alone unless the object list also has `person`.
