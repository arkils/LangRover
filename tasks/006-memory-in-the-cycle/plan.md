# 006 memory in the cycle

- Spec: specs/features/006-memory-in-the-cycle/spec.md
- Decision: planning/decisions/002-code-owns-the-map.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Depends on `003-room-sketch`, `004-sightings`, and `005-command-trace`. This file is the queue.

## Steps

1. After `read_world_state` in `app.py`, update the place and the sightings. Do this on a greet cycle too.
2. Add the short summary to the human message in `decide_and_act`. A cycle that does not greet makes one `invoke`. A cycle that already greeted skips `invoke`.
3. After the action runs, record it on the trace. A greet's bow or wiggle counts. When the action was a move, arm the next sense to create a place.
4. Save the JSON file only when real sensors are on. Do not remove the distance check from task `007`.
5. Extend `tests/test_agent.py` to show the summary in the human message without a live model. Assert a greet cycle records the action and does not call the model. Assert simulation writes no file.
6. Update `specs/system/decision-cycle.md`. Redraw the "How a cycle works" diagram in `README.md`: sense, update memory, greet or one tool call, act, record. Keep the distance check and the greet step if those tasks have already drawn them. Update any `docs/` page that repeats the old cycle.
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
- Recording the command has to happen after execution, or a failed action is stored as a success. A greet cycle has to be recorded too, or the sketch misses the bow and the wiggle.
- Do not delete the distance check while editing `app.py`. Task `007` owns it.
- Wiring the file save into the loop on a laptop would overwrite a real room. The real-sensor gate from task 003 has to stay in force here.
