# 010 An unsafe drive turns or stops

- Date: 2026-12-12
- Status: decided
- Binds: tasks/007-motion-safety/

## Decision

If the model, or the text fallback, asks for a forward or a turn that the distances forbid, the rover does not run that move.

It turns 45 degrees toward the side with more room, counting only sides that are not under `CRITICAL_DISTANCE_CM`. If those open sides are equal, it turns left. If both sides are under the limit, it stops.

A move that is already allowed runs as asked. A clear left turn stays left even when the right side is larger.

Unparsed text that would have moved forward uses this same replacement. When the front is clear, unparsed text still moves forward 30 cm.

## Rejected

- Stopping whenever a side is open, and waiting for the next cycle to pick a direction.
- Overriding a safe requested turn because the other side has more room.

## Consequence

Task `007-motion-safety` applies this replacement to navigation tools and to `_execute_text_fallback`. It does not apply it inside a greeting.
