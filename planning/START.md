# Start here

- Phase: planning
- Next step: the room-memory queue and the motion-safety queue are written. Do not implement them.

## What you do in this chat

You are a fellow designer. Both designs are chosen. Implementation has not started.

1. Say that you are in the planning phase and that you will not change code.
2. Room memory: [2026-12-12-memory-architecture.md](2026-12-12-memory-architecture.md). Tasks `002-rear-distance` through `006-memory-in-the-cycle`.
3. Motion safety: [2026-12-12-motion-safety.md](2026-12-12-motion-safety.md). Task `007-motion-safety`. It does not depend on the memory tasks.
4. Decisions live in [decisions/](decisions/). Specs for `002` through `007` are `draft`. Do not edit `src/`. Do not set a spec to `accepted`.
5. A new idea is a new discussion file in this folder. Agreement writes decisions and draft tasks. It does not implement them.
6. Implementation starts only after the user sets `phase: development` in `docs/phase.md` and accepts a spec.

## Already decided

- The repo layout, specs, and task workflow exist. Do not reorganize them in this phase.
- Planning notes live in `planning/`. The phase switch is `docs/phase.md`. The publish switch is `docs/agent-access.md`.
- The rover is a simple machine that drives around and greets people and pets.
- The room is a sketch of places and commanded links. Code writes it. The model reads a short summary. One tool call per cycle.
- Every stop is a new place. A sighting is the kind and the place. No names.
- One JSON file stores the sketch, sightings, and the recent commands. It is written only when real sensors are on.
- Retrieval is not queued. There is no Chroma step to remove.
- Distance limits are enforced in code. Front uses `MIN_SAFE_DISTANCE_CM` (30). A side uses `CRITICAL_DISTANCE_CM` (25). A reading of `0`, missing, or below `0` blocks that direction.
- An unsafe drive turns 45 degrees toward the more open allowed side, or stops when both sides are blocked. A safe request is left alone.
- A blocked greeting step is skipped and the rest of that greeting does not run. The hello still prints. The wiggle is not replaced by an avoidance turn.
- Implementing a queued task updates the system spec, the `README.md` cycle diagram or the prose beside it, and any `docs/` page that repeats that behavior. Task `006` changes the diagram for memory. Task `007` adds the distance check. Whichever lands second keeps both.
- Chassis: one firmware. A startup setting selects `skid4` (four driven wheels, tank turn) or `diff2` (left and right wheels, free center ball, spin in place). The brain still sends move, turn, and stop. Arc turns and speed trim wait.

## In discussion

Battery power: [2026-12-12-power.md](2026-12-12-power.md). The Pi 5 boots from wall USB-C and does not boot from the battery regulator. Not decided yet: whether the motors share that 5 V output, and how 5 V is plugged into the Pi.

## Not decided

Nothing inside the room-memory, motion-safety, or chassis designs. A draft task for the chassis switch is the remaining write-up. An arc turn and a left/right speed trim stay later.
