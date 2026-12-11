# 004 Rear distance on the sketch

- Date: 2026-12-12
- Status: decided
- Binds: tasks/002-rear-distance/, tasks/003-room-sketch/

## Decision

Each place stores four distances: front, left, right, and rear. The ESP32 already reads the rear ultrasonic. `WorldState` drops that reading today. The sketch needs it.

## Rejected

- A three-sided place that ignores a sensor the firmware already samples.
- Closing the other sensor gaps in the same task. A reading of `0` still becomes 200 cm. A firmware timeout of `-1.0` is still unchanged.

## Consequence

Task `002-rear-distance` puts rear on `WorldState`. Task `003-room-sketch` copies all four distances onto the place.
