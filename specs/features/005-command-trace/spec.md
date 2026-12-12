# 005 command trace

- Status: implemented
- Task: tasks/005-command-trace/
- Decision: planning/decisions/003-json-memory-file.md
- Depends on: specs/features/003-room-sketch/spec.md

## Problem

The next cycle cannot see what the rover just did. A short trace of recent commands gives the model that context without a second LLM call.

## Behavior

The trace is a capped list of the most recent commands that ran. Five entries is the cap unless implementation finds a clearer bound. Each entry stores the command, its arguments, and whether the action reported success.

Navigation commands and skill calls that ran both belong on the trace. A greet may appear as a command that ran. That is not an "already greeted" flag on a sighting, and it does not by itself block another greet.

The trace is a section of the one room JSON file. Real sensors load and save it with the sketch. Simulation keeps it in memory and does not touch the file.

The prompt summary is task 006. This task only stores the trace and can return it to the caller.

When this is implemented, record the trace in the sketch system spec and in the sketch description in `README.md`.

## Out of scope

- Blocking a repeated greet in code.
- Changing how tool calls are executed.
- A vector store of old commands.

## Acceptance

- [x] A command that ran is visible on the trace for the next cycle.
- [x] The list never grows past the cap. The oldest entry drops.
- [x] An entry shows success or failure of that action.
- [x] A greet on the trace does not remove or alter sighting rows.
- [x] Simulation does not write the room file.
- [x] The sketch system spec and `README.md` describe the capped trace.
