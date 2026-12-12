# 014 No ultrasonic cleanup yet

- Date: 2026-12-12
- Status: decided
- Binds: none. No task is queued. Also binds the sensor clause of tasks/007-motion-safety/.

## Decision

Wrong HC-SR04 readings stay as they are until the sensors are replaced. A `0` or missing reading still becomes 200 cm. A timeout of `-1.0` still fails `WorldState`. Motion safety does not dig out the raw sample to override that.

## Rejected

- A filter, an average, or a "bad reading means blocked" rule as a substitute for better sensors.

## Consequence

No feature spec for sensor quality. Task `007-motion-safety` compares the distances it is given with 30 cm and 25 cm. It does not treat the 200 cm stand-in as a special case.
