# Implementation sequence

- Phase: development
- First task: `002-rear-distance` (implemented)
- Next task: none. This queue is finished.
- Last task: `010-architecture-diagrams` (implemented)

The specs are `draft` until the session that builds one sets that spec to `accepted`. Then it does the plan, fills `test-record.md`, and sets the spec to `implemented`. One task at a time. Do not start a task whose dependency is not `implemented`.

`agent_git_write` stays `false`. Edit files. Do not commit or push unless the user asks and that flag is `true`.

Each task updates the system spec, the `README.md` diagram or the prose beside it, and any `docs/` page that repeats the behavior, in the same change as the code.

## Group 1 — sensors and motion

These do not depend on each other. Do them in this order.

1. `002-rear-distance` (implemented). `WorldState` keeps the rear ultrasonic. Leave `0` becoming 200 cm, and leave `-1.0`, alone.
2. `008-motor-reply` (implemented). The ESP32 acks when it accepts a move, then runs the wheels without blocking serial. The Pi waits once.
3. `007-motion-safety` (implemented). A close move turns toward the open side, or stops. Greeting motions use the same check. A stored 200 cm looks open.

## Group 2 — greeting

4. `009-greet-on-sight` (implemented). After `007`. Order is cat, then dog, then person. A new winner skips the model call and runs the skill. One greet while that kind stays in view. The greet path stays inside the memory wrap from `006`.

## Group 3 — memory

5. `003-room-sketch` (implemented). After `002`. Places and commanded links. Sensing again without a move updates the current place. After a move, the next sense opens a place. The JSON file is read and written only when real sensors are on.
6. `004-sightings` (implemented). After `003`. Kind and place. No names.
7. `005-command-trace` (implemented). After `003`. Last five commands, and whether the action call returned.
8. `006-memory-in-the-cycle` (implemented). After `004` and `005`. Update the sketch and record the action on every cycle, including a greet that skipped the model. The distance check from `007` stays.

## Group 4 — pictures

9. `010-architecture-diagrams` (implemented). After `002` through `009`. `docs/architecture.md` matches the code. `planning/2026-12-12-architecture-diagrams.md` stays the pre-build snapshot.

## Not in this run

- Chassis switch (`skid4` / `diff2`). Decided in [2026-12-12-chassis.md](2026-12-12-chassis.md). No task file.
- Arc turns, left/right speed trim, ultrasonic cleanup, retrieval, Hailo.
