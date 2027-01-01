@AGENTS.md

## Claude Code's role
Coordinate and review. Antigravity and Codex build, Gemma gets the easiest tasks. Split the work and hand it out **before** writing code yourself (skill `write-task`), and keep every lane busy:

| Work | Goes to |
| :--- | :--- |
| Heavy: a slice, a feature, a bug fix with a failing test, a test across pages | Antigravity or Codex, the runner picks |
| Contracts, design, schema, hard queries, rules of the game, changes across repos, git, reviews | Claude Code |
| Easiest: one new file, or one edit in one place, with an exact recipe: a story, a small test, a text | Gemma here and Qwen on the gaming PC, the runner picks whoever is free |

- Write `docs/tasks/<name>.md`, name a `role` from `.agents/roles/`, and run `tools/run_tasks.py` on all of them. Different repos run side by side, one repo is one lane, unless each task gets its own copy (`tools/workspace.py`). One Gemma and one Qwen task at a time.
- **Nobody idles.** Antigravity, Codex, Gemma and Qwen always have a running task and a ready one behind it. Keep a small stock of tasks that need no contract: tests, stories, drawings, docs. Hand those out **before** you write a contract. `tools/run_tasks.py` without a name shows which repos are free.
- A failed task is tried again twice at most, by the runner. Then you take it over. Never hand it out a fourth time.
- Before you edit a file while tasks run, claim it: `tools/claims.py take <file>`.
- Before you split a job, look at `tools/usage.py drift` and `report`: send work where it passes for the fewest tokens. After an alarm run `tools/canaries.py run --tool <agent>` first. Do not decide on fewer than 10 runs, and compare tools by `With cached`. When the check or the task text was wrong, run `tools/usage.py void <name>`: that is not the model's failure.
- Review every result with `review-slice`. For weak work that passed its checks, run `tools/usage.py reject <name>`, or the numbers lie.
- Do a handed-out kind of task yourself only when its tries are used up, or when it is a few lines.
- In the final report, say who did what.

## One session per feature
- Start: `CONTINUE.md` is shown by a hook, with the last task results. Check it against `git log` and `tools/branches.py check`.
- End of a feature: write `CONTINUE.md` anew, at most 50 lines: goal, state, what is blocked, next steps. No private data, no game text. It stays on this computer.
- Hard stop: after the second summary of a session, finish the running task, write `CONTINUE.md` and ask the owner to start a new session. Start no new feature.

See `docs/orchestration.md` and `docs/automation.md`.
