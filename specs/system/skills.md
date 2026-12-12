# Skills

A skill is a named behavior the model can call as a tool. Adding one means subclassing `Skill` and registering an instance. The agent and the system prompt do not need a new branch for each skill.

## Contract

`Skill` (`src/langrover/skills/base.py`) requires:

- `name`: unique snake_case tool name
- `description`: shown to the model
- `trigger_objects`: YOLO class names that make the skill relevant
- `execute(context) -> str`

`SkillContext` carries the current `WorldState` and the active `RobotActions`.

`SkillRegistry.register` raises `ValueError` when the name is already present. `get_triggered_skills` returns skills whose trigger names overlap the detected object names, case-insensitive. `to_langchain_tools` wraps every registered skill. The wrapper prints the optional `reason`, calls `execute`, and prints the result string.

## Built-ins

`get_default_skills()` returns these three, registered from `app.py` before the agent is created:

- `greet_person` — trigger `person`. Stops, turns left 20, right 40, left 20.
- `greet_cat` — trigger `cat`. Turns left 20, right 40, left 20.
- `greet_dog` — trigger `dog`. Moves forward 10 cm, then stops.

Each greeting prints its hello, then checks every motion with the same distance limits as driving. A clear step runs. The first blocked step is skipped, the rover stops, and later steps do not run. That skip is not replaced by a turn toward the open side. A greeting whose steps are all clear still runs the sequence above.

`run_cycle` in `app.py` greets before the model when the camera has a new winner. Order is cat, then dog, then person. `people_count > 0` counts as a person only when no cat and no dog are present. The latch stores that kind. The same winner on the next cycle does not greet again, and the model is asked. One cycle with no winner clears the latch. A different winner, including a cat that appears while a person is latched, is greeted on that cycle. The greet calls the skill's `execute`, so the distance check still applies. There is no name and no `PersonSafetySkill`.

Trigger names are a hint in the human message. The model can still call any registered skill on a cycle that does not greet on sight.
