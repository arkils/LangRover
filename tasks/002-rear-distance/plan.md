# 002 rear distance

- Spec: specs/features/002-rear-distance/spec.md
- Decision: planning/decisions/004-rear-distance-on-the-sketch.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Set the spec to `accepted` only when implementation is allowed. This file is the queue.

## Steps

1. Add `rear_distance_cm` to `WorldState` with the same bounds as the other distances.
2. Fill it from `read_world_state`. Simulation uses the same random range as the other sides. The real path copies `SensorArray`'s rear reading.
3. Leave the `0` to 200 cm substitution and the `-1.0` timeout behavior as they are.
4. Extend `tests/test_world.py` for the new field. Do not call a live LLM, camera, or serial port.
5. Update the docs that describe distances, in the same change. `specs/system/world-state.md`. Remove only the rear-distance bullet from `specs/system/known-gaps.md` and from the known-gaps list in `README.md`. If the "How a cycle works" diagram still implies three distances, name rear there too.
6. Fill `test-record.md` before calling the task done. Then set the spec to `implemented`.

## Files

- `src/langrover/world/state.py`
- `src/langrover/world/simulator.py`
- `tests/test_world.py`
- `specs/system/world-state.md`
- `specs/system/known-gaps.md`
- `README.md` — known-gaps list, and the cycle diagram if it names the distances

## Risks

- A rear timeout of `-1.0` will fail `WorldState` validation, the same way a front timeout does today. This task does not fix that.
- Callers that build a `WorldState` by hand must pass the new field.
