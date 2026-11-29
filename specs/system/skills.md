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

There is no `PersonSafetySkill`. A detected person is a greeting, not a hard stop. The stop inside `greet_person` runs only if the model calls that skill.

Trigger names are a hint in the human message. The model can still call any registered skill.
