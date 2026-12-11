# 005 command trace

- Spec: specs/features/005-command-trace/spec.md
- Decision: planning/decisions/003-json-memory-file.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Depends on `003-room-sketch`. This file is the queue.

## Steps

1. Add a trace section on the same JSON document as the sketch. Cap it at five entries.
2. Record navigation commands and skill calls after they run, with success or failure.
3. Do not add a greeted flag, and do not change greeting skills.
4. Leave the prompt unchanged. Task 006 prints the trace in the summary.
5. Test the cap, success, and failure with scripted calls. No live LLM or serial port.
6. Update the sketch system spec. In the same change, mention the trace in the sketch description in `README.md`. The cycle diagram itself changes in task 006.
7. Fill `test-record.md` before calling the task done.

## Files

- The memory module added in `003-room-sketch`
- `tests/` for the trace
- The sketch system spec
- `README.md` — the sketch description gains the trace

## Risks

- GPIO moves longer than 0.5 s are already reported as a failed send while the ESP32 keeps moving. The trace will record that reported failure. This task does not fix the ack timeout.
- Task 006 must be the only place that puts the trace into the prompt, or the cycle changes twice.
