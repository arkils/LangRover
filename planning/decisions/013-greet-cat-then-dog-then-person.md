# 013 Greet cat, then dog, then person

- Date: 2026-12-12
- Status: decided
- Binds: tasks/009-greet-on-sight/

## Decision

If the camera sees a cat, a dog, or a person, the rover greets on that cycle and does not ask the model to drive. Order is cat, then dog, then person. A cat wins over a dog and a person.

One greet while that winning kind stays in view. Later cycles while it remains the winner ask the model and do not greet again. One cycle with that kind absent clears the latch. A new winner is greeted on the cycle it appears.

The greeting motions still obey the distance rules from task `007` once that task is in place.

## Rejected

- Waiting for the model to call `greet_person`, `greet_dog`, or `greet_cat`.
- The order person, then dog, then cat.
- Greeting again on every cycle while the same kind stays in view.

## Consequence

Task `009-greet-on-sight` runs the matching built-in skill from the camera list. The latch is the winning kind, not a name.
