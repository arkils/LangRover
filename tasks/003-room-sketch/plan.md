# 003 room sketch

- Spec: specs/features/003-room-sketch/spec.md
- Decisions: planning/decisions/001-sketch-not-rag.md, planning/decisions/003-json-memory-file.md, planning/decisions/006-no-place-merge.md, planning/decisions/008-room-file-on-real-sensors.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Depends on `002-rear-distance`. This file is the queue.

## Steps

1. Add a sketch model: places, commanded links, guessed heading. Place 0 is the start.
2. Update the current place when a sense happens and no move has been recorded since the last sense. After a forward or a turn, the next sense creates a place and a link.
3. Copy all four distances onto the place. Do not merge places by guessed distance.
4. Load and save one JSON file only when real sensors are on. Gitignore that file. Simulation keeps the sketch in memory and does not touch the file.
5. Leave the model prompt alone. Task 006 inserts the summary.
6. Add tests that build a sketch from scripted senses and commands. No live LLM, camera, or serial port. Assert that simulation does not create the file.
7. Add the system spec for the sketch. In the same change, add the memory package to the project-layout table in `README.md`, and a short description of the sketch next to the cycle diagram. The diagram's arrows change in task 006, when the loop actually uses the sketch.
8. Fill `test-record.md` before calling the task done.

## Files

- New memory module under `src/langrover/`
- `tests/` for the sketch
- `.gitignore` for the room file
- A new file under `specs/system/` for the sketch
- `README.md` — layout table and a short sketch description beside the cycle diagram

## Risks

- Guessed heading will drift. The sketch must keep labeling it as a guess, including in anything printed for a person.
- Task 004 and task 005 will add sections to this same JSON. Leave room for those keys.
- `002-rear-distance` must land first, or a place cannot store rear.
