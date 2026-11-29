# Planning phase

- Date: 2026-11-29
- Status: decided

## What we decided

The repository process is in place. The next stretch of work is design, not implementation.

While `docs/phase.md` says `phase: planning`:

- The agent is a fellow designer.
- We talk through an idea, then the agent writes that conversation into `planning/`.
- No code changes. No tests, firmware, scripts, or config edits.
- Feature specs and tasks for implementation wait until we switch phase.

Switching to development is a one-line edit in `docs/phase.md`: set `phase: development`. That is a later decision. Commit and push stay with the user while `agent_git_write` is `false`.

## Handoff

A new chat will not see this conversation. The next agent reads `AGENTS.md`, then `planning/START.md`. Its first job is to confirm the planning phase and ask what we design. No topic is chosen yet.

## Still open

What we design first. No enhancement is chosen yet.
