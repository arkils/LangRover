# Decision cycle

Entry point: `python -m langrover` (`src/langrover/app.py`).

Each cycle:

1. `read_world_state()` builds a `WorldState` from distance sensors and vision. `app.py` prints it as `[SENSORS]`.
2. `decide_and_act()` prints that same snapshot again, then sends one chat completion with tools bound.
3. The model returns tool calls, or plain text that is parsed as a fallback.
4. If this is not the last cycle, the process sleeps `DECISION_CYCLE_DELAY` seconds. The loop runs `SIMULATION_STEPS` times.

This is one `llm.bind_tools(...).invoke([SystemMessage, HumanMessage])` per cycle. It is not a LangChain ReAct `AgentExecutor`, and nothing sets `max_iterations`.

## Tools

Navigation tools, built each cycle over the active `RobotActions`:

- `move_forward(distance_cm)` — clamped to 10–100
- `turn_left(degrees)` — clamped to 15–90
- `turn_right(degrees)` — clamped to 15–90
- `stop()`

Skill tools come from `SkillRegistry.to_langchain_tools`. Each skill tool takes an optional `reason` string.

The prompt tells the model to call exactly one tool. The code executes every tool call in the response, in order.

## Prompt

`ROBOT_SYSTEM_PROMPT` (`src/langrover/brain/prompts.py`) tells the model:

- Never `move_forward` when front distance is under 30 cm.
- Never turn toward a side under 25 cm.
- When `people_count > 0` or a `person` object is present, call `greet_person`.
- Prefer a relevant skill over raw navigation when a known object is detected.

The human message lists front, left, and right distances, `target_visible`, detected objects, and a `RELEVANT SKILLS` hint from `get_triggered_skills`.

## Text fallback

If the response has no `tool_calls`, the lowercased text is tested in this order, and the first hit wins: `move_forward`, `turn_right`, `turn_left`, `stop`. `turn_right` is tested before `turn_left`. The number is the first four digit characters after that keyword, then clamped the same way as the tools. Defaults when no digit is present: 30 cm, 45 degrees. If none of those words appear, the fallback calls `move_forward(30)`.

## Errors

Any exception in the invoke or tool execution calls `robot_actions.stop()` and prints an error. `KeyboardInterrupt` in the main loop also calls `stop()`. GPIO mode calls `cleanup()` in a `finally` block when the actions object has that method.

## What is not enforced in code

The 30 cm and 25 cm limits are prompt text. `decide_and_act` does not reject `move_forward` or a turn before the model is called. See [known gaps](known-gaps.md).
