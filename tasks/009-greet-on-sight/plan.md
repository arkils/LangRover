# 009 greet on sight

- Spec: specs/features/009-greet-on-sight/spec.md
- Decision: planning/decisions/013-greet-cat-then-dog-then-person.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. This file is the queue. It does not depend on `008-motor-reply`. It composes with `007-motion-safety`: the greet motions use that check once `007` is implemented.

## Steps

1. Before `decide_and_act`, choose the winner from the camera objects: cat, then dog, then person. Treat `people_count > 0` as a person only when no cat and no dog are present.
2. If the winner is new, run the matching built-in skill and skip the model call for that cycle. Remember the kind. If a memory update already wraps the cycle, leave that wrap in place and let it record the greet.
3. If the winner is the remembered kind, call the model and do not greet.
4. If the remembered kind is missing this cycle, forget it.
5. Test with scripted `VisionData` and a fake action object. No live model, camera, or serial port. Cover cat-over-dog, dog-over-person, the latch, the clear, and a cat arriving while a person is latched.
6. Update `specs/system/decision-cycle.md`, `specs/system/skills.md`, and `specs/system/known-gaps.md`. Redraw the `README.md` cycle diagram so the greet happens before the model is asked. Keep memory and safety steps already drawn by tasks `006` and `007`. Update any `docs/` page that says greeting waits for the model.
7. Fill `test-record.md` before calling the task done.

## Files

- `src/langrover/app.py`
- `src/langrover/skills/builtin.py` only if the skill lookup needs a helper
- `tests/test_agent.py` or `tests/test_skills.py`
- `specs/system/decision-cycle.md`
- `specs/system/skills.md`
- `specs/system/known-gaps.md`
- `README.md` — the cycle diagram
- Any `docs/` page that repeats the old greet rule

## Risks

- Greeting and then also calling the model in the same cycle would bow and drive. The greet cycle has to skip the model call. It must not skip a memory update that already wraps the cycle.
- `people_count` can be set with no `person` object in the mock detector. The spec counts that as a person only when no cat or dog is present.
- Task `007` wraps greet motions in the distance check. This task must call the same skill `execute` path, not a second copy of the wiggle.
