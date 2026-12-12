# 008 motor reply — test record

- Spec: specs/features/008-motor-reply/spec.md
- Date: 2026-12-12

## Ran

- `./venv/bin/python -m pytest -v` — 21 passed. No live model, camera, or serial port.
- `tests/test_motor_reply.py::test_long_move_succeeds_when_ack_is_immediate` — `motor_forward` with duration 3.0 s returns success when `ack` `status` `ok` is already queued. Elapsed time stayed under 0.5 s. The sent command still carries `duration` 3.0.
- `tests/test_motor_reply.py::test_missing_ack_fails_inside_the_listen_window` — the same 3.0 s command returns failure when no ack arrives. The call lasted at least 0.5 s and under 1 s, so the listen window is still 0.5 s and not the move duration.
- `tests/test_motor_reply.py::test_gpio_waits_once_for_the_computed_duration` — `GPIORobotActions` sleeps once per move: 3.0 s for 30 cm, 0.5 s for 45°, 1.0 s for 90°. `stop` adds no sleep. The motor stand-in returns at once, the same shape as an early ack, and the sleep still happens.

## Not run

- The sketch was not compiled or flashed. Pytest cannot show that a stop mid-move halts the wheels, or that a sensor command during a timed move still gets a reply. Those are in `firmware/esp32/esp32_firmware.ino`: the motor handler acks before it changes the pins, and `loop` calls `serviceMotionDeadline()` instead of `delay(duration)`.
