# 002 Code owns the map

- Date: 2026-12-12
- Status: decided
- Binds: tasks/006-memory-in-the-cycle/

## Decision

Code updates the sketch after sensing and after a command. The model reads a short summary in the human message. It does not write coordinates. The decision stays one `bind_tools` plus `invoke` per cycle.

## Rejected

- Letting the model author the map.
- A ReAct loop, a second model call, or a planner that replaces `decide_and_act`. The model still chooses the one tool. The sketch is context.

## Consequence

Task `006-memory-in-the-cycle` inserts the summary into the existing cycle. It does not add another LLM call.
