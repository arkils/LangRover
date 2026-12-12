# Working phase

Agents read this before changing the repository. One line is the switch.

```
phase: development
```

`planning` means the agent is a designer. It discusses with you and writes the discussion into markdown under `planning/`. It does not change code, tests, firmware, or config.

`development` means the agent may implement an accepted feature spec, still obeying `docs/agent-access.md` for commit and push.

Change `planning` to `development` in the line above when you want implementation to start. Change it back to `planning` to return to design only.
