# Tasks

Every feature spec has a task folder with the same `NNN-slug`.

| File | When |
|------|------|
| `plan.md` | Before code. Links the spec and lists steps, files, and risks. |
| `test-record.md` | Before the task is called done. Commands, results, and what was not run. |

## plan.md template

```markdown
# NNN slug

- Spec: specs/features/NNN-slug/spec.md
- Status: planned

## Steps

1. ...

## Files

- ...

## Risks

- ...
```

## test-record.md template

```markdown
# NNN slug — test record

- Spec: specs/features/NNN-slug/spec.md
- Date: YYYY-MM-DD

## Ran

- `command` — pass or fail, and what it showed

## Not run

- What was skipped and why
```

Do not mark a task done with an empty test record.
