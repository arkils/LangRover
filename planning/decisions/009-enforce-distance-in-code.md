# 009 Enforce distance in code

- Date: 2026-12-12
- Status: decided
- Binds: tasks/007-motion-safety/

## Decision

The distance limits are enforced when a move is about to run. The prompt is not the only guard.

Front motion is blocked when the front reading is under `MIN_SAFE_DISTANCE_CM` (30). A turn is blocked when that side is under `CRITICAL_DISTANCE_CM` (25). The check and the prompt both read those config fields. The check uses the distances it is given, including a `0` that has already been stored as 200 cm.

Rear is not part of the rule. There is no backward command.

## Rejected

- Leaving the limits as prompt text.
- A separate rule that treats a failed or zero reading as blocked. The ultrasonics stay as they are until the sensors are replaced. See [014](014-no-ultrasonic-cleanup.md).
- Using the room sketch instead of the current distances.

## Consequence

Task `007-motion-safety` adds the check on navigation, the text fallback, and greeting motions. `MAX_FORWARD_DISTANCE_CM` and `MAX_TURN_DEGREES` stay unread.
