# 011 A greeting skips a blocked step

- Date: 2026-12-12
- Status: decided
- Binds: tasks/007-motion-safety/

## Decision

`greet_dog`, `greet_person`, and `greet_cat` use the same distance limits as driving. The hello still prints.

Each motion in the greeting is checked. A step that would move into a blocked direction is skipped, and the rest of that greeting's motion does not run. The rover stops. A step that is clear still runs before a later blocked step.

The greeting does not turn toward the open side in place of the skipped step.

## Rejected

- Letting the 10 cm dog bow, or the left-right wiggle, ignore the distances.
- Replacing a blocked wiggle with the navigation avoidance turn.

## Consequence

Task `007-motion-safety` checks each greeting motion. The spoken hello is not a motion and is not skipped.
