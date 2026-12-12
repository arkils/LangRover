# Specs

Specs are the source of truth for LangRover behavior. `docs/` holds operator procedures and links here. Do not restate behavior in a second document.

## Two kinds

**System specs** (`specs/system/`) describe behavior that exists today, including known gaps.

**Feature specs** (`specs/features/NNN-slug/spec.md`) propose a change. No behavior change starts without an accepted feature spec. The matching task lives at `tasks/NNN-slug/`.

Numbering is shared. Feature `003-foo` and task `003-foo` are the same piece of work. Take the next free number.

## Feature spec template

Copy this to `specs/features/NNN-slug/spec.md`.

```markdown
# NNN slug

- Status: draft
- Task: tasks/NNN-slug/

## Problem

What is wrong or missing.

## Behavior

Observable inputs, outputs, and invariants. Name the system spec this will update.

## Out of scope

What this change will not do.

## Acceptance

- [ ] Named check a test or a manual run can show
```

Status moves `draft` → `accepted` → `implemented`. Implementation starts only at `accepted`. Set `implemented` when `tasks/NNN-slug/test-record.md` is filled.

## System specs

- [Decision cycle](system/decision-cycle.md)
- [Room sketch](system/room-sketch.md)
- [World state](system/world-state.md)
- [Skills](system/skills.md)
- [Actions and hardware](system/actions-and-hardware.md)
- [ESP32 protocol](system/esp32-protocol.md)
- [Configuration](system/config.md)
- [Known gaps](system/known-gaps.md)

A behavior change updates the matching system spec in the same task.
