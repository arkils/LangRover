# 010 architecture diagrams

- Status: implemented
- Task: tasks/010-architecture-diagrams/
- Decision: planning/decisions/015-diagrams-after-the-queue.md
- Depends on: specs/features/002-rear-distance/spec.md, specs/features/003-room-sketch/spec.md, specs/features/004-sightings/spec.md, specs/features/005-command-trace/spec.md, specs/features/006-memory-in-the-cycle/spec.md, specs/features/007-motion-safety/spec.md, specs/features/008-motor-reply/spec.md, specs/features/009-greet-on-sight/spec.md

## Problem

[planning/2026-12-12-architecture-diagrams.md](../../../planning/2026-12-12-architecture-diagrams.md) is in the repo. It splits "running today" from "decided, not built." After tasks `002` through `009` land, that split is stale. The rover needs one set of diagrams that match the code.

## Behavior

Do this only after `002` through `009` are implemented. Read the code, `specs/system/`, and [docs/hardware.md](../../../docs/hardware.md). Write `docs/architecture.md` with these pictures:

- High-level rover: Pi, ESP32, battery, buck, drivers, motors, ultrasonics, optional camera.
- The decision cycle as the code actually runs it, including greet-on-sight, the room sketch, the distance check, and the early motor ack, for whichever of those the finished code contains.
- Power and signal connections. Common ground. Motor VM on the battery. Buck only to the Pi. Not a part-by-part circuit. Do not invent a buck part number or capacitor values.
- ESP32 pin groups, taken from `hardware/pins.py` and the sketch, which must still agree.
- The agent: one `bind_tools` and one `invoke`, then tool calls or the text fallback.

Label a step only if the code does it. Do not draw `diff2` or an arc turn unless a chassis task has been implemented. Do not draw an ultrasonic filter. Wrong samples stay as they are.

Leave [planning/2026-12-12-architecture-diagrams.md](../../../planning/2026-12-12-architecture-diagrams.md) in place as the pre-build snapshot. Point `README.md` at `docs/architecture.md`. If the README cycle diagram and `docs/architecture.md` disagree, make them agree with the code.

## Out of scope

- Implementing `002` through `009`.
- The chassis switch, arc turns, speed trim, and ultrasonic cleanup.
- A schematic with every resistor, capacitor, and regulator part.

## Acceptance

- [x] `docs/architecture.md` exists and matches the code after `002` through `009`.
- [x] The five pictures above are in that file.
- [x] The planning snapshot is still in the repo and is described as the pre-build record.
- [x] `README.md` links to `docs/architecture.md`.
- [x] No diagram shows a chassis mode or a sensor filter that the code does not have.
