# Motion safety

- Date: 2026-12-12
- Status: decided
- Queue: task `007-motion-safety`, spec still `draft`

## What this rover is

LangRover drives around and greets people and pets. The distance limits today are sentences in the prompt. If the model asks for a blocked move, or replies with text the parser does not understand, the rover can drive forward into something close.

This design does not change the room-memory queue. Tasks `002` through `006` stay draft, and they still do not enforce these distances.

## What we decided

The model is still called once per cycle. The check runs as a move is about to execute. Navigation tools, the text fallback, and greeting motions all pass through it.

- Front under `MIN_SAFE_DISTANCE_CM` (30): no forward motion.
- A side under `CRITICAL_DISTANCE_CM` (25): no turn toward that side.
- The check and the prompt both use those config fields.
- A requested move that is already safe is left alone. A clear left turn stays a left turn even when the right side is more open.
- The check uses the distances it is given. A `0` that has already become 200 cm looks open. Ultrasonic cleanup waits for better sensors. See [2026-12-12-ultrasonics.md](2026-12-12-ultrasonics.md).
- Rear is not part of this rule. There is no backward move.

If a forward or a turn is forbidden, the rover turns 45 degrees toward the side with more room, among sides that are not themselves under 25 cm. Equal open sides turn left. If both sides are under 25 cm, it stops.

Unparsed model text uses that same replacement. When the front is clear, unparsed text still moves forward 30 cm.

A greeting still prints hello. Each step of the bow or the wiggle is checked. A blocked step is skipped, and the rest of that greeting's motion does not run. The rover stops. It does not turn the wiggle into an avoidance turn. A step that is clear still runs.

## Rejected

- Stopping and waiting for the next cycle when one side is still open.
- Letting the dog bow or the wiggle ignore the distances.
- Replacing a blocked wiggle with a turn the other way.
- Using the room sketch as the safety sensor. The check uses the current distances.
- A second model call, or a planner.

## Still open

Nothing in this design.

## Docs when the task is implemented

Update `specs/system/decision-cycle.md`, `specs/system/skills.md`, `specs/system/config.md`, and `specs/system/known-gaps.md` in the same change. Remove the bullets that say the 30 cm and 25 cm limits are only prompt text, and that the fallback drives forward when it cannot parse. Redraw the "How a cycle works" diagram in `README.md` so the check is visible. If task `006` has already added memory to that diagram, keep the memory step and add the check. Update any `docs/` page that still says the limits are prompt-only.

## Records

Decisions: [009](decisions/009-enforce-distance-in-code.md), [010](decisions/010-unsafe-drive-turns-or-stops.md), [011](decisions/011-greeting-skips-blocked-motion.md).

Later task: `007-motion-safety`. The spec is `draft`. It is not permission to code.
