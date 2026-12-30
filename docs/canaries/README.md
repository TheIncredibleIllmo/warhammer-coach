# Canary tasks

Five small tasks that never change. Every agent gets the same ones after a change of model, tool or rules, so that we see whether it got better or worse.

| Task | What it tests | Gemma too |
| :--- | :--- | :--- |
| `endpoint` | A new slice with `Result<T>` and a contract | no |
| `query` | A slow query, with the same answer afterwards | no |
| `edge-test` | Tests that catch planted bugs | yes |
| `refactor` | Moving parts of a component without changing it | no |
| `broken-build` | Finding a build error, and the bug behind it | no |

- Run: `tools/canaries.py run --tool <gemma|antigravity|copilot|claude>`. Report: `tools/canaries.py report`.
- Each runs in its own copy of the project, on the commits in its `at:` line. `fixtures.py` prepares the copy and checks what a test cannot see.
- Do not change a canary. A changed one cannot be compared with its older runs: write a new one instead.
- Five tasks are a smoke alarm, not a measurement. One failed run means "look at it", not "this model is worse".
