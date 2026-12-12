# 015 Diagrams after the queue

- Date: 2026-12-12
- Status: decided
- Binds: tasks/010-architecture-diagrams/

## Decision

The pictures in [planning/2026-12-12-architecture-diagrams.md](../2026-12-12-architecture-diagrams.md) are already in the repo. They are a snapshot from planning: what runs today, and what tasks `002` through `009` only decided.

After those tasks are implemented, one pass redraws the diagrams from the code. That pass does not start earlier. The snapshot stays as the record of what we drew before the build.

## Rejected

- Treating the planning snapshot as the picture of the finished rover.
- Redrawing on every task. Tasks `006`, `007`, and `009` already update the cycle diagram in `README.md` as they land. Task `010` is the full set, once, at the end.

## Consequence

Task `010-architecture-diagrams` waits until `002` through `009` are implemented. It writes `docs/architecture.md` from the code and the hardware notes.
