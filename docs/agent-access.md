# Agent git access

Agents may edit files in this repository. Publishing is a separate switch.

```
agent_git_write: false
```

`false` means an agent must not run `git commit`, `git push`, or `gh` commands that publish to GitHub. The user commits and pushes.

Set the value to `true` to allow an agent to commit and push when you ask for that in the same request. Leave it `false` to keep publishing in your hands.
