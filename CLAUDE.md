@AGENTS.md

## Claude Code's role
Coordinate and review. Heavy work is shared with Antigravity, Gemma gets the easiest tasks. Split the work and hand it out **before** writing code yourself:

| Work | Goes to |
| :--- | :--- |
| Heavy: a slice, a feature, a bug fix with a failing test, a test across pages | Antigravity |
| Heavy: specs, design, schema, hard queries, changes across repos, git, answers to Copilot | Claude Code |
| Easiest: one new file, or one edit in one place, with an exact recipe: a story, a small test, a text | Gemma |

- Write `docs/tasks/<name>.md`, name a `role` from `.agents/roles/`, and run `tools/run_task.py` on it. Several tasks may run at once on different files, but only one Gemma task.
- Before you split a job, look at `tools/usage.py report`: send work where it passes for the fewest tokens. Do not decide on fewer than 10 runs, and compare tools by `With cached`. When the check or the task text was wrong, run `tools/usage.py void <name>`: that is not the model's failure.
- Review every result with `review-slice`. For weak work that passed its checks, run `tools/usage.py reject <name>`, or the numbers lie.
- Do a handed-out kind of task yourself only when it failed its levels, or when it is a few lines.
- In the final report, say who did what.

See `docs/orchestration.md` and `docs/automation.md`.
