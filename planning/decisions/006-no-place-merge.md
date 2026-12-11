# 006 No place merge

- Date: 2026-12-12
- Status: decided
- Binds: tasks/003-room-sketch/

## Decision

Every stop is a new place. The sketch does not merge stops by guessed distance.

Sensing again without a move updates the current place. After `move_forward`, `turn_left`, or `turn_right`, the next sense creates a new place. The link records the command. `stop`, and a greet, stay at the current place.

A merge threshold waits until a real drive shows the drift.

## Rejected

- Treating stops within 50 cm, 100 cm, or 150 cm as the same place. The pose is too rough for that rule now.

## Consequence

Task `003-room-sketch` creates a place from the command history, not from a distance check. Returning to a corner creates a new place.
