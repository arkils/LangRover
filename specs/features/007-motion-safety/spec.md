# 007 motion safety

- Status: draft
- Task: tasks/007-motion-safety/
- Decisions: planning/decisions/009-enforce-distance-in-code.md, planning/decisions/010-unsafe-drive-turns-or-stops.md, planning/decisions/011-greeting-skips-blocked-motion.md

## Problem

The 30 cm and 25 cm limits are prompt text. `decide_and_act` runs `move_forward` when the front reading is under 30 cm if the model asks. The text fallback does the same when it cannot parse an action, by calling `move_forward(30)`. Greeting skills move without looking at the distances. `greet_dog` drives forward 10 cm. `greet_person` and `greet_cat` turn left and right.

`MIN_SAFE_DISTANCE_CM` and `CRITICAL_DISTANCE_CM` exist on `Config` and nothing reads them.

## Behavior

One check runs as a motion is about to execute. Navigation tools, the text fallback, and the three greeting skills use it. The cycle is still one `bind_tools` plus `invoke`.

Distances:

- Front under `MIN_SAFE_DISTANCE_CM` blocks forward. The default is 30.
- A side under `CRITICAL_DISTANCE_CM` blocks a turn toward that side. The default is 25.
- The system prompt states those same config values.
- A reading of `0`, missing, or below `0` blocks that direction. The 200 cm value substituted for `0` or missing is not clearance for this check.
- Rear is not consulted. There is no backward command.

A requested move that these rules allow runs unchanged. A clear left turn stays a left turn when the right side is more open.

When a navigation tool or the text fallback asks for a forbidden forward or turn:

- Turn 45 degrees toward the side with the greater distance, among sides that are not under `CRITICAL_DISTANCE_CM`.
- If those two sides are equal, turn left.
- If both sides are under the limit, stop.

Unparsed text still moves forward 30 cm when the front is clear. When the front is blocked, unparsed text uses the replacement above instead of `move_forward(30)`.

Greetings print the hello first. Then each motion is checked. A clear step runs. The first blocked step is skipped, the rover stops, and later steps in that greeting do not run. A blocked greeting step is not replaced by a turn toward the open side.

`stop` is always allowed.

`MAX_FORWARD_DISTANCE_CM` and `MAX_TURN_DEGREES` stay unread. The tool clamps of 10–100 cm and 15–90 degrees stay as they are. The 45 degree replacement is inside that turn clamp.

This task does not depend on tasks `002` through `006`. Those tasks do not enforce these distances.

When this is implemented, update `specs/system/decision-cycle.md`, `specs/system/skills.md`, `specs/system/config.md`, and `specs/system/known-gaps.md`. Remove the bullets that say the limits are only prompt text and that the fallback drives forward when it cannot parse. Redraw the "How a cycle works" diagram in `README.md` so the check is visible before the motors run. If task `006` has already added memory to that diagram, keep the memory step and add the check. Update any `docs/` page that still says the limits are prompt-only.

## Out of scope

- The room sketch, sightings, the command trace, and retrieval.
- A second model call or a planner.
- Rear-distance safety, the serial ack timeout, and the other known gaps.
- Reading `MAX_FORWARD_DISTANCE_CM` or `MAX_TURN_DEGREES`.
- Changing the greeting text or the shape of a greeting whose steps are all clear.

## Acceptance

- [ ] `move_forward` with front under `MIN_SAFE_DISTANCE_CM` does not drive forward. The rover turns 45 degrees toward the more open allowed side, or stops when both sides are blocked.
- [ ] A turn toward a side under `CRITICAL_DISTANCE_CM` does not turn that way. The same replacement applies.
- [ ] A clear requested turn runs as asked when the other side has more room.
- [ ] Unparsed text does not call `move_forward(30)` when the front is blocked. It still does when the front is clear.
- [ ] A front or side reading of `0`, missing, or below `0` blocks that direction. It is not treated as 200 cm of room.
- [ ] `greet_dog` prints the hello and does not bow forward when the front is blocked. The rover stops.
- [ ] A greeting wiggle runs a clear first step, skips the first blocked step, stops, and does not run the remaining steps. It does not substitute an avoidance turn.
- [ ] The system prompt quotes the same distances the check uses.
- [ ] The cycle still makes one model call.
- [ ] `specs/system/`, the `README.md` cycle diagram, and any `docs/` page that described prompt-only limits match this behavior.
