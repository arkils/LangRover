# 008 motor reply

- Status: implemented
- Task: tasks/008-motor-reply/
- Decision: planning/decisions/012-ack-before-motion.md

## Problem

The ESP32 runs a timed move inside the serial command handler, using `delay`, and only then sends `ack`. The Pi listens for 0.5 s. A move longer than that is reported as a failed send while the wheels keep turning. `GPIORobotActions` then sleeps the same duration again. A stop sent during the move is unread until the delay ends.

A 30 cm forward is about 3 s. The dog bow is about 1 s. A 20 degree wiggle is about 0.2 s and already fits in the 0.5 s listen.

## Behavior

The sketch sends `ack` with `status` `ok` as soon as the motor command is accepted, then starts the wheels. The timed stop is scheduled without blocking `loop`. Serial commands keep being read.

- `stop` cancels a running timed move and stops the wheels.
- A newer `forward`, `backward`, `turn_left`, or `turn_right` cancels the previous timed move and becomes the current one. It is acked immediately too.
- The Pi still listens for 0.5 s. An ack in that window is success.
- `GPIORobotActions` waits once, for the duration it computed. It does not add a second wait after a late ack, and it does not treat an early ack as a reason to skip that one wait.

Untimed moves, duration `0`, still run until `stop`, and still ack immediately.

When this is implemented, update `specs/system/esp32-protocol.md`, `specs/system/actions-and-hardware.md`, and `specs/system/known-gaps.md`. Remove the bullet that says a move longer than 0.5 s is a failed send and that Python sleeps again. Update any `docs/` page that repeats that sentence.

## Out of scope

- Changing the 10 cm/s or 90 degrees/s guesses.
- The chassis switch.
- Greeting policy.
- Wheel encoders.

## Acceptance

- [x] A timed move longer than 0.5 s receives `ack` before the wheels finish, and the Python call returns success.
- [x] The wheels still run for the commanded duration, and the Pi waits that duration once.
- [x] `stop` during a timed move stops the wheels without waiting for the old duration to elapse.
- [x] A sensor command sent during a timed move still gets a response.
- [x] The protocol spec, the actions spec, the known-gaps list, and any repeating doc no longer describe the late ack.
