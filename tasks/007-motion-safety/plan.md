# 007 motion safety

- Spec: specs/features/007-motion-safety/spec.md
- Decisions: planning/decisions/009-enforce-distance-in-code.md, planning/decisions/010-unsafe-drive-turns-or-stops.md, planning/decisions/011-greeting-skips-blocked-motion.md
- Status: planned

Do not start while `docs/phase.md` says `phase: planning`, or while the spec is `draft`. This file is the queue. It does not depend on tasks `002` through `006`.

## Steps

1. Add one distance check used by navigation tools, `_execute_text_fallback`, and the three greeting skills. Read `MIN_SAFE_DISTANCE_CM` and `CRITICAL_DISTANCE_CM`. Treat `0`, missing, and below `0` as blocked. Do not treat the 200 cm stand-in as clearance.
2. When a navigation move or a fallback move is forbidden, turn 45 degrees toward the more open allowed side. Equal open sides turn left. Both sides blocked means stop. Leave an already-safe request unchanged, including a clear turn toward the nearer side.
3. Keep unparsed text as `move_forward(30)` only when the front is clear.
4. In each greeting, print the hello, run clear steps in order, and on the first blocked step stop without running the rest and without substituting an avoidance turn.
5. Make `ROBOT_SYSTEM_PROMPT` state the same two config distances.
6. Test with scripted distances and a fake action object. No live LLM, camera, or serial port. Cover a blocked forward, a blocked turn, a safe turn that is not overridden, unparsed text, a zero reading, the dog bow, and a wiggle that stops at the first blocked step.
7. Update `specs/system/decision-cycle.md`, `specs/system/skills.md`, `specs/system/config.md`, and `specs/system/known-gaps.md`. Remove the prompt-only limit bullets and the fallback-drives-forward bullet. Redraw the "How a cycle works" diagram in `README.md` so the check sits before the motors. If task `006` has already drawn the memory steps, keep them and add the check. Update any `docs/` page that still says the limits are prompt-only.
8. Fill `test-record.md` before calling the task done. Then set the spec to `implemented`.

## Files

- `src/langrover/brain/agent.py`
- `src/langrover/brain/prompts.py`
- `src/langrover/skills/builtin.py`
- A shared check those three can call
- `tests/test_agent.py`
- `tests/test_skills.py`
- `specs/system/decision-cycle.md`
- `specs/system/skills.md`
- `specs/system/config.md`
- `specs/system/known-gaps.md`
- `README.md` — the cycle diagram and the known-gaps list
- Any `docs/` page that repeats the prompt-only limits

## Risks

- `read_world_state` turns `0` and missing into 200 cm before `WorldState` is built. The check has to see the raw reading, or that substitution will hide a blocked side.
- A firmware timeout of `-1.0` currently fails `WorldState` validation and the cycle raises. This task must block that direction instead of counting it as open. It does not have to repair every other sensor gap.
- Greeting code calls `turn_left` and `move_forward` on `RobotActions` directly. If the check lives only on the navigation tools, the bow and the wiggle will skip it.
- Task `006` also redraws the cycle diagram. Whichever task lands second has to keep both the memory steps and this check.
- GPIO moves longer than 0.5 s are still reported as a failed send. This task does not change that.
