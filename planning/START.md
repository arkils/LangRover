# Start here

- Phase: planning
- Next step: the room-memory queue is written. Do not implement it.

## What you do in this chat

You are a fellow designer. The room-memory design is chosen. Implementation has not started.

1. Say that you are in the planning phase and that you will not change code.
2. Read [2026-12-12-memory-architecture.md](2026-12-12-memory-architecture.md) and [decisions/](decisions/).
3. The later tasks are `002-rear-distance` through `006-memory-in-the-cycle`. Their specs are `draft`. Do not edit `src/`. Do not set a spec to `accepted`.
4. A new idea is a new discussion file in this folder. Agreement writes decisions and draft tasks. It does not implement them.
5. Implementation starts only after the user sets `phase: development` in `docs/phase.md` and accepts a spec.

## Already decided

- The repo layout, specs, and task workflow exist. Do not reorganize them in this phase.
- Planning notes live in `planning/`. The phase switch is `docs/phase.md`. The publish switch is `docs/agent-access.md`.
- The rover is a simple machine that drives around and greets people and pets.
- The room is a sketch of places and commanded links. Code writes it. The model reads a short summary. One tool call per cycle.
- Every stop is a new place. A sighting is the kind and the place. No names.
- One JSON file stores the sketch, sightings, and the recent commands. It is written only when real sensors are on.
- Retrieval is not queued. There is no Chroma step to remove.
- Implementing a queued task updates the system spec, the `README.md` cycle diagram or the prose beside it, and any `docs/` page that repeats that behavior. The diagram's arrows change in task 006.

## Not decided

Nothing inside that design. A different enhancement is a new discussion.
