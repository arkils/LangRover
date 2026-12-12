# 008 motor reply

- Spec: specs/features/008-motor-reply/spec.md
- Decision: planning/decisions/012-ack-before-motion.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. This file is the queue.

## Steps

1. In the ESP32 sketch, send the motor `ack` before the timed run. Replace the blocking `delay` in the motor helpers with a deadline checked from `loop`.
2. `stop` and a newer motor command cancel that deadline and apply immediately.
3. Leave the Pi's listen timeout at 0.5 s. Success stays "ack arrived in that window."
4. Leave the single duration sleep in `GPIORobotActions`. Do not add a second wait.
5. Test the Python success path with a fake serial response that acks at once. No live ESP32 in pytest. Record in `test-record.md` that the sketch was not flashed unless a bench run was actually done.
6. Update `specs/system/esp32-protocol.md`, `specs/system/actions-and-hardware.md`, and `specs/system/known-gaps.md`. Update any `docs/` page that says a long move is a failed send.

## Files

- `firmware/esp32/esp32_firmware.ino`
- `src/langrover/hardware/esp32_serial.py` only if the success check needs a comment or a tighter read of the early ack
- `src/langrover/actions/gpio_actions.py` only to keep the single wait honest
- `tests/` for the early-ack success path
- `specs/system/esp32-protocol.md`
- `specs/system/actions-and-hardware.md`
- `specs/system/known-gaps.md`
- Any `docs/` page that repeats the late-ack sentence

## Risks

- `delay` inside `motorForward` and the other helpers is what blocks Core 0. A deadline that is only checked after `processCommand` returns will still block if any helper keeps the delay.
- Task `005` will record this success or failure. An early ack must mean the command was accepted, not that the wheels have already stopped.
- Flashing the ESP32 is a bench step. Pytest cannot show that a stop mid-move works.
