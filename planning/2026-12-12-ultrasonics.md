# Ultrasonics stay noisy

- Date: 2026-12-12
- Status: decided
- Queue: none

The HC-SR04 readings are wrong some of the time. That stays as it is until the rover has better distance sensors.

`read_world_state` still turns `0` or missing into 200 cm. A timeout of `-1.0` still fails `WorldState`. No task will smooth, filter, or replace those readings.

Motion safety uses the distances it is given. It does not look behind the 200 cm stand-in for a failed reading. A bad sample that became 200 cm looks open. That is accepted until the sensors change.
