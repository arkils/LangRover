# 012 Answer before the wheels move

- Date: 2026-12-12
- Status: decided
- Binds: tasks/008-motor-reply/

## Decision

The ESP32 answers a motor command as soon as it accepts it. The timed run does not block the serial reader. The Pi treats that answer, if it arrives within 0.5 s, as success. It waits once for the duration it already computed. It does not wait a second time because the answer was late.

A stop, or a newer motor command, cancels the timed run that is still going.

## Rejected

- Leaving the answer until after `delay(duration)`.
- Stretching the Pi's wait to the full duration and still sleeping again afterward.

## Consequence

Task `008-motor-reply` changes the sketch and the Python client's reading of success. Short moves and long moves use the same rule.
