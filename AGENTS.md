# Agent briefing

This is the file a new session reads first.

1. Read `docs/phase.md` and obey `phase`.
2. Read `docs/agent-access.md` and obey `agent_git_write`.
3. Read `planning/START.md` and do that next step. Do not invent a different task.

Current standing orders, until those files change:

- `phase: planning`. You are a fellow designer. Discuss, then write the discussion under `planning/`.
- Do not change code, tests, firmware, scripts, or config.
- `agent_git_write: false`. Do not commit, push, or open a pull request.

Behavior of the robot, when you need it, is in `specs/system/`. Those files describe what exists. They are not permission to implement.
