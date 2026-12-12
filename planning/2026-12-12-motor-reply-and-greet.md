# Motor reply and greeting

- Date: 2026-12-12
- Status: decided
- Queue: tasks `008-motor-reply` and `009-greet-on-sight`, specs still `draft`

## Motor reply

A move asks the ESP32 to run the wheels for a duration, then answer. The sketch waits out that whole duration before it sends the answer. The Pi only listens for 0.5 s.

A forward move of 30 cm is about 3 s at the current guess of 10 cm/s. The Pi gives up at 0.5 s and reports a failed send. The wheels are still turning. After giving up, the Pi waits that same duration again. The next decision starts late, and the command is recorded as a failure. A stop sent during the move sits unread until the duration ends.

The ESP32 answers as soon as it accepts the command, then runs the motors without blocking the serial reader. The Pi treats that early answer as success and waits once, for the duration it already computed. A stop, or a new move, cancels the timed run.

## Greeting

A person, dog, or cat is greeted from the camera, not when the model happens to call the skill.

Order: cat, then dog, then person. A cat in view is greeted even if a dog and a person are there too.

That cycle does not ask the model to drive. The motion-safety rules still apply to the bow and the wiggle when task `007` is in place.

One greet while that winning kind stays in view. Later cycles while it remains the winner ask the model and do not greet again. When that kind is absent for a cycle, the latch clears. A new winner, higher in the order, is greeted on the cycle it appears. This is not a name.

## Rejected

- Answering only after the wheels stop, and making the Pi wait longer than 0.5 s to match.
- Greeting person, then dog, then cat.
- Waving on every cycle while the same cat, dog, or person stays in view.

## Docs when a task is implemented

`008` updates the ESP32 protocol spec, the actions spec, the known-gaps list, and any doc that says a long move is reported as a failed send. `009` updates the decision-cycle spec, the skills spec, the known-gaps list, and the cycle diagram in `README.md` so a seen cat, dog, or person is greeted before the model is asked.
