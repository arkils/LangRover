# 010 architecture diagrams

- Spec: specs/features/010-architecture-diagrams/spec.md
- Decision: planning/decisions/015-diagrams-after-the-queue.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. Do not start until tasks `002` through `009` are implemented. This file is the queue.

## Steps

1. Read the finished cycle in `src/langrover/`, the ESP32 sketch, `specs/system/`, and `docs/hardware.md`.
2. Write `docs/architecture.md` with the high-level rover, the cycle, the power and signal connections, the ESP32 pin groups, and the agent flow. Match the code. Do not copy a "not built" label for a step that has shipped.
3. Leave `planning/2026-12-12-architecture-diagrams.md` as the pre-build snapshot. Say that in `docs/architecture.md`.
4. Point `README.md` at `docs/architecture.md`. If the README cycle diagram disagrees with the code, fix the README diagram in this same change.
5. Do not draw `diff2`, an arc turn, or an ultrasonic filter unless that behavior is actually in the code.
6. Fill `test-record.md` with what you compared against the code. There is no pytest for pictures. Say that the diagrams were read against the files, and that hardware was not electrically checked.

## Files

- `docs/architecture.md` — new
- `README.md` — link, and the cycle diagram if it drifted
- `planning/2026-12-12-architecture-diagrams.md` — left as the snapshot; a one-line pointer to `docs/architecture.md` is enough

## Risks

- Starting this before `009` leaves the greet order or the motor ack wrong in the picture.
- Tasks `006`, `007`, and `009` each touch the README cycle diagram. This task is the reconciliation, not a fourth competing picture.
- Pin numbers must be copied from the sketch and `pins.py`. If those two disagree, stop and record the disagreement. Do not pick one silently.
