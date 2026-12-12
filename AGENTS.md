# Agent briefing

This is the file a new session reads first.

1. Read `docs/phase.md` and obey `phase`.
2. Read `docs/agent-access.md` and obey `agent_git_write`.
3. Read `planning/START.md` and do that next step. Do not invent a different task.

Current standing orders, until those files change:

- `phase: development`. The queue in `planning/IMPLEMENT.md` is finished. `002` through `010` are implemented. Do not invent a task.
- Do not start the chassis switch, arc turns, speed trim, ultrasonic cleanup, retrieval, or Hailo. Those have no task file.
- `agent_git_write: false`. Do not commit, push, or open a pull request.

Behavior that exists today is in `specs/system/`. An accepted feature spec is the permission to change it. A `draft` spec is not.
