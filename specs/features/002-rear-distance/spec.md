# 002 rear distance

- Status: implemented
- Task: tasks/002-rear-distance/
- Decision: planning/decisions/004-rear-distance-on-the-sketch.md

## Problem

The ESP32 reads a rear ultrasonic. `SensorArray` can return it. `WorldState` has no rear field, and `read_world_state` drops the reading. A place on the room sketch needs four sides.

## Behavior

`WorldState` gains `rear_distance_cm`, with the same bounds as the other three distances: 0 to 500.

`read_world_state` fills it.

- Real sensors: copy the rear reading from the sensor array. Do not drop it.
- Simulation: a random distance in the same range already used for front, left, and right.

A reading of `0` still becomes 200 cm. A firmware timeout of `-1.0` is still unchanged. Those stay known gaps.

The human prompt does not change in this task. The decision cycle does not change.

When this is implemented, update the docs in the same change: `specs/system/world-state.md`, the rear-distance bullet in `specs/system/known-gaps.md`, and the same bullet in `README.md`. Leave the other gap bullets. If the "How a cycle works" diagram names the distances, include rear.

## Out of scope

- The room sketch, the JSON file, sightings, and the command trace.
- Fixing `0` becoming 200 cm, or `WorldState` rejecting `-1.0`.
- Changing the ESP32 firmware or the pin map.

## Acceptance

- [x] `WorldState` accepts `rear_distance_cm` from 0 to 500.
- [x] A simulated `read_world_state` sets `rear_distance_cm` inside that range.
- [x] The real-sensor path copies the rear reading onto `WorldState` instead of discarding it.
- [x] `0` and `-1.0` behave as they do today.
- [x] The system prompt and the human message are unchanged.
- [x] `README.md` and `specs/system/` no longer say the rear reading is dropped.
