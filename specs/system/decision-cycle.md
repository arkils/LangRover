# Decision cycle

Entry point: `python -m langrover` (`src/langrover/app.py`). Pictures of this loop are in [docs/architecture.md](../../docs/architecture.md).

Each cycle:

1. `read_world_state()` builds a `WorldState` from distance sensors and vision. `app.py` prints it as `[SENSORS]`.
2. `run_cycle()` updates the room sketch from that snapshot: a pending move opens a new place, otherwise the current place keeps its distances, and sightings are refreshed. See [room-sketch.md](room-sketch.md).
3. It looks for a greet winner: cat, then dog, then person. `people_count > 0` counts as a person only when no cat and no dog are present. A new winner runs that built-in skill and does not call the model. The latch stores the kind. The same winner on a later cycle does not greet again. One cycle with no winner clears the latch.
4. When this cycle did not greet, `decide_and_act()` prints the sensor snapshot again, then sends one chat completion with tools bound. The human message includes the memory summary: place id, guessed heading, four distances, sightings as kind and place, and the recent trace.
5. The model returns tool calls, or plain text that is parsed as a fallback. The distance check runs inside the tool or the skill.
6. The cycle records what actually ran. A successful `move_forward`, `turn_left`, or `turn_right` arms the next sense to open a place. A greet is one trace entry. The room file is written only when real sensors are on.
7. If this is not the last cycle, the process sleeps `DECISION_CYCLE_DELAY` seconds. The loop runs `SIMULATION_STEPS` times.

A cycle that greets makes no model call. A cycle that does not greet makes one `llm.bind_tools(...).invoke([SystemMessage, HumanMessage])`. It is not a LangChain ReAct `AgentExecutor`, and nothing sets `max_iterations`. The greet path is inside the same memory update.

## Tools

Navigation tools, built each cycle over the active `RobotActions`:

- `move_forward(distance_cm)` — clamped to 10–100
- `turn_left(degrees)` — clamped to 15–90
- `turn_right(degrees)` — clamped to 15–90
- `stop()`

Skill tools come from `SkillRegistry.to_langchain_tools`. Each skill tool takes an optional `reason` string.

The prompt tells the model to call exactly one tool. The code executes every tool call in the response, in order.

## Prompt

`system_prompt()` (`src/langrover/brain/prompts.py`) tells the model:

- Never `move_forward` when front distance is under `MIN_SAFE_DISTANCE_CM` (30).
- Never turn toward a side under `CRITICAL_DISTANCE_CM` (25).
- When `people_count > 0` or a `person` object is present, call `greet_person`.
- Prefer a relevant skill over raw navigation when a known object is detected.

Those two numbers are read from `Config` in the same call that builds the prompt. The human message lists front, left, and right distances, `target_visible`, detected objects, and a `RELEVANT SKILLS` hint from `get_triggered_skills`. It does not list rear.

## Distance check

The check runs when a motion is about to execute, after the model call. Navigation tools, the text fallback, and the three greeting skills use `actions/motion_check.py`. Rear is not consulted.

- Front under `MIN_SAFE_DISTANCE_CM` blocks forward.
- A side under `CRITICAL_DISTANCE_CM` blocks a turn toward that side.
- `stop` is always allowed.
- A stored 200 cm looks open. A timeout of `-1.0` still fails `WorldState` before this check.

A navigation or fallback move that the distances allow runs as asked, including a clear turn toward the nearer side. A forbidden forward or turn becomes a 45 degree turn toward the side with more room, counting only sides that are not under `CRITICAL_DISTANCE_CM`. Equal open sides turn left. Both sides blocked means stop.

A greeting prints its hello first. Each later step is checked. A clear step runs. The first blocked step is skipped, the rover stops, and later steps in that greeting do not run. A blocked greeting step is not replaced by the 45 degree turn.

## Text fallback

If the response has no `tool_calls`, the lowercased text is tested in this order, and the first hit wins: `move_forward`, `turn_right`, `turn_left`, `stop`. `turn_right` is tested before `turn_left`. The number is the first four digit characters after that keyword, then clamped the same way as the tools. Defaults when no digit is present: 30 cm, 45 degrees. If none of those words appear, the fallback asks for `move_forward(30)`, and the distance check above either runs that or replaces it.

## Errors

Any exception in the invoke or tool execution calls `robot_actions.stop()` and prints an error. `KeyboardInterrupt` in the main loop also calls `stop()`. GPIO mode calls `cleanup()` in a `finally` block when the actions object has that method.

## What is not enforced in code

The distance check does not run before the model call. It does run inside a greet-on-sight skill. `MAX_FORWARD_DISTANCE_CM` and `MAX_TURN_DEGREES` are not read. The tool clamps stay 10–100 cm and 15–90 degrees. See [known gaps](known-gaps.md).
