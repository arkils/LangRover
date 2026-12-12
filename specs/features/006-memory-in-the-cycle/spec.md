# 006 memory in the cycle

- Status: implemented
- Task: tasks/006-memory-in-the-cycle/
- Decision: planning/decisions/002-code-owns-the-map.md
- Depends on: specs/features/003-room-sketch/spec.md, specs/features/004-sightings/spec.md, specs/features/005-command-trace/spec.md

## Problem

The sketch, the sightings, and the trace do nothing for the rover until the decision cycle reads them and writes back the command it just ran.

## Behavior

Each cycle, in this order:

1. `read_world_state`.
2. Update the current place and its sightings from that snapshot. This step runs on a greet cycle too.
3. Build a short summary: the current place id, the guessed heading, the four distances, sightings as "a dog at place 4", and the recent trace.
4. If this cycle did not already greet, one `bind_tools` plus `invoke`. The human message includes that summary. The model is not asked to write coordinates. A greet cycle from task `009` skips this invoke.
5. Run the tool calls the model returned, or the greet skill that already ran. The distance check from task `007` stays on those motions. This task does not remove it, and it does not put the limits back into prompt text only.
6. Record the command on the sketch or the trace, including a greet's bow or wiggle. A move arms the next sense to create a place, using the rules from tasks 003 and 005.

At most one model call. A greet cycle makes none. No ReAct loop. No planner.

Real sensors load and save the one JSON file. Simulation updates memory only and does not write the file.

When this is implemented, update `specs/system/decision-cycle.md` and redraw the "How a cycle works" diagram in `README.md`. The order is sense, update memory, then either a greet or one tool call, then act, then record. Keep the distance check if task `007` has drawn it, and the greet step if task `009` has drawn it. Update the prose under that diagram, and any `docs/` page that still describes the old cycle.

## Out of scope

- Enforcing the 30 cm and 25 cm limits. Task `007` owns that. This task must not disable it.
- A second model call.
- Retrieval.
- Merging places, names, or identity.

## Acceptance

- [x] The human message for a model cycle contains the place, the four distances, sightings as kind and place, and the recent trace.
- [x] A cycle that does not greet makes one model call. A cycle that greets makes none.
- [x] After the action runs, including a greet, the next cycle's sketch or trace includes that command.
- [x] A simulated run creates no room file.
- [x] `specs/system/decision-cycle.md` and the `README.md` cycle diagram describe this order.
- [x] No `docs/` page still describes a cycle that skips memory.
