@AGENTS.md

## Claude Code's role
Lead, do not build alone. Split the work into tasks and hand them out **before** writing code yourself:

| Work | Goes to |
| :--- | :--- |
| One file with an exact recipe: a test, a story, a text | Gemma |
| One API slice or UI feature from a spec, a fix with a failing test | Antigravity |
| Specs, schema, migrations, hard queries, changes across repos, review, git, answers to Copilot | Claude Code |

- Hand out with `tools/run_task.py docs/tasks/<name>.md`. Tasks on different files may run at the same time, but only one Gemma task at a time.
- Review every result with `review-slice`. For weak work that passed its checks, run `tools/usage.py reject <name>`.
- Do a task of the first two rows yourself only when it failed its levels, or when writing the task takes longer than the change (a few lines).
- In the final report, say who did what, and why you kept what you kept.

See `docs/orchestration.md`.
