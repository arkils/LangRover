# 009 greet on sight

- Status: implemented
- Task: tasks/009-greet-on-sight/
- Decision: planning/decisions/013-greet-cat-then-dog-then-person.md

## Problem

`greet_cat`, `greet_dog`, and `greet_person` run only when the model calls them. A cat, dog, or person in view can be ignored for a plain drive.

## Behavior

At the start of a cycle, look at the camera objects. The winner is the first kind present in this order: `cat`, `dog`, `person`. `people_count > 0` counts as a person when no cat and no dog are present.

If there is a winner, and it is not the kind already greeted while it stayed in view, run that built-in skill and do not call the model on that cycle. Skipping the model does not skip a memory update or a command record that already wraps the cycle. The greet motions are the command that gets recorded. If task `006` is not in the cycle yet, this task only greets and skips the model. Task `006` adds the wrap later, including on this path.

If the winner is the same kind as the latch, skip the greet and ask the model as usual.

If that kind is absent for a cycle, clear the latch. A different winner is greeted on the cycle it becomes the winner. A cat that appears while a person is latched is greeted, because a cat outranks a person.

The latch stores a kind, not a name.

When task `007-motion-safety` is in place, the bow and the wiggle still go through that distance check. This task does not enforce those distances by itself.

When this is implemented, update `specs/system/decision-cycle.md`, `specs/system/skills.md`, and `specs/system/known-gaps.md`. Remove the bullet that says a person is greeted only if the model calls `greet_person`. Redraw the "How a cycle works" diagram in `README.md` so a seen cat, dog, or person is greeted before the model is asked. If tasks `006` or `007` have already changed that diagram, keep their steps and add this one. Update any `docs/` page that still says greeting waits for the model.

## Out of scope

- Names, face recognition, and "the same cat."
- Changing the bow or the wiggle motions.
- The motor ack timing.
- Greeting kinds other than cat, dog, and person.

## Acceptance

- [x] A cat in view runs `greet_cat` and the model is not called on that cycle, even if a dog and a person are also in view. A memory update that already wraps the cycle still runs.
- [x] With no cat, a dog runs `greet_dog` ahead of a person.
- [x] With no cat and no dog, a person, or `people_count > 0`, runs `greet_person`.
- [x] The next cycle while that same winner stays in view asks the model and does not greet again.
- [x] One cycle with that kind absent clears the latch. The next appearance greets again.
- [x] The decision-cycle spec, the skills spec, the known-gaps list, and the `README.md` cycle diagram describe this order.
