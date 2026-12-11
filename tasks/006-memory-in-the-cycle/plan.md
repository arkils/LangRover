# 006 memory in the cycle

- Spec: specs/features/006-memory-in-the-cycle/spec.md
- Decision: planning/decisions/002-code-owns-the-map.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Depends on `003-room-sketch`, `004-sightings`, and `005-command-trace`. This file is the queue.

## Steps

1. After `read_world_state` in `app.py`, update the place and the sightings.
2. Add the short summary to the human message in `decide_and_act`. Keep a single `invoke`.
3. After the tool calls run, record the command on the trace and, when it was a move, arm the next sense to create a place.
4. Save the JSON file only when real sensors are on.
5. Extend `tests/test_agent.py` to show the summary in the human message without a live model. Assert simulation writes no file.
6. Update `specs/system/decision-cycle.md`. In the same change, redraw the "How a cycle works" diagram in `README.md` so it shows sense, update memory, summary, one tool call, act, then record. Update the prose under that diagram, and any `docs/` page that repeats the old cycle.
7. Fill `test-record.md` before calling the task done.

## Files

- `src/langrover/app.py`
- `src/langrover/brain/agent.py`
- The memory module from the earlier tasks
- `tests/test_agent.py`
- `specs/system/decision-cycle.md`
- `README.md` — the "How a cycle works" diagram and the prose under it
- Any `docs/` page that repeats the old cycle

## Risks

- The prompt already asks for exactly one tool, and the code runs every tool call. The summary must not be written so that it invites a second style of call.
- Recording the command has to happen after execution, or a failed action is stored as a success.
- Wiring the file save into the loop on a laptop would overwrite a real room. The real-sensor gate from task 003 has to stay in force here.
