# Agent briefing

This is the file a new session reads first.

1. Read `docs/phase.md` and obey `phase`.
2. Read `docs/agent-access.md` and obey `agent_git_write`.
3. Read `planning/START.md` and do that next step. Do not invent a different task.

Current standing orders, until those files change:

- `phase: development`. Implement the next task in `planning/IMPLEMENT.md`. The first is `002-rear-distance`.
- Set that spec to `accepted`, do its plan, update `specs/system/` and the docs that repeat the behavior, fill the test record, then set the spec to `implemented`.
- One task. Do not invent a different one. Do not start `010` early.
- `agent_git_write: false`. Do not commit, push, or open a pull request.

Behavior that exists today is in `specs/system/`. An accepted feature spec is the permission to change it. A `draft` spec is not.
