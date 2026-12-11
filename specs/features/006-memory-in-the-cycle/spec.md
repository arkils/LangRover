# 006 memory in the cycle

- Status: draft
- Task: tasks/006-memory-in-the-cycle/
- Decision: planning/decisions/002-code-owns-the-map.md
- Depends on: specs/features/003-room-sketch/spec.md, specs/features/004-sightings/spec.md, specs/features/005-command-trace/spec.md

## Problem

The sketch, the sightings, and the trace do nothing for the rover until the decision cycle reads them and writes back the command it just ran.

## Behavior

Each cycle, in this order:

1. `read_world_state`.
2. Update the current place and its sightings from that snapshot.
3. Build a short summary: the current place id, the guessed heading, the four distances, sightings as "a dog at place 4", and the recent trace.
4. One `bind_tools` plus `invoke`. The human message includes that summary. The model is not asked to write coordinates.
5. Run the tool calls the model returned, as today.
6. Record the command on the sketch or the trace, using the rules from tasks 003 and 005.

Still one model call. No ReAct loop. No planner. Safety distances stay prompt text, as they are today.

Real sensors load and save the one JSON file. Simulation updates memory only and does not write the file.

When this is implemented, update `specs/system/decision-cycle.md` and redraw the "How a cycle works" diagram in `README.md` so both show the same order: sense, update memory, summary, one tool call, act, record. Update the prose under that diagram, and any `docs/` page that still describes the old cycle.

## Out of scope

- Enforcing the 30 cm and 25 cm limits in code.
- A second model call.
- Retrieval.
- Merging places, names, or identity.

## Acceptance

- [ ] The human message for a cycle contains the place, the four distances, sightings as kind and place, and the recent trace.
- [ ] The process still makes one model call in that cycle.
- [ ] After the action runs, the next cycle's sketch or trace includes that command.
- [ ] A simulated run creates no room file.
- [ ] `specs/system/decision-cycle.md` and the `README.md` cycle diagram describe this order.
- [ ] No `docs/` page still describes a cycle that skips memory.
