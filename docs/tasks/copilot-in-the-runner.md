---
role: implementer
edit: tools/run_task.py, tools/usage.py
read: tools/test_run_task.py
verify: python3 -m unittest tools/test_run_task.py
---
Add GitHub Copilot's command line as a second tool for level 2. Do not change any test. Four tests fail until this is done: `test_copilot_works_from_the_same_task_and_is_logged`, `test_an_old_usage_file_is_never_counted_again`, `test_level_two_first_tries_the_tool_it_knows_least_about`, `test_level_two_learns_who_is_best_for_each_role`.

`tools/run_task.py`
- `COPILOT = Runner("copilot", 2, os.environ.get("COACH_COPILOT_MODEL", "gpt-6.1-terra"), sessions=2, seconds=900, budget=300_000)`.
- Its command, from `COPILOT_BIN` or `copilot`: `--reasoning-effort medium --output-format json --no-ask-user --no-auto-update --disable-builtin-mcps --trust-folder --max-ai-credits 60`, then `--available-tools view,apply_patch,edit,create,glob,rg,grep,skill` (as one value), `--allow-tool write`, and `--usage-output-file` with a file in `WORK`. Comment why: no connectors, and only the commands that build and test (`dotnet build`, `dotnet test`, `npm run`, `npx vitest`); whatever no rule allows is refused, and the credit limit is the brake because tokens are only known at the end. The prompt stays the last argument, after `-p`.
- Live output: the session id is in the `session.start` message, `data.sessionId`.
- Tokens come from the usage file when the session has ended: for each model in `modelMetrics`, `usage`. Delete the file before a session starts, so an old one is never read. A missing or broken file is no error: the tokens stay 0.
  In = `inputTokens` minus `cacheReadTokens`. Cached = `cacheReadTokens`. Out = `outputTokens`. The model is the one with the most output.
- The ledger record gets `credits`: `totalNanoAiu` / 10^9 of all sessions, rounded to 2 decimals, or `None` for other tools.
- `--tool` also accepts `copilot`.
- `second_level` chooses between Antigravity and Copilot, whichever are installed. Sonnet only when neither is. Look only at judged runs of level 2 with the same role as the task (no role is a role too).
  Both have `usage.ENOUGH_RUNS`: the one with the lowest `usage.per_pass` goes first, and one that never passed comes last. Otherwise the one with fewer runs goes first, Antigravity on a tie.
- Update the text at the top of the file.

`tools/usage.py`
- The Tasks table gets a last column `Credits`: the sum, or `-` when no run has any. Old records have no `credits`.
- `advice()` also covers `copilot`.

At most 3 parameters per function. Standard library only. Match the style of the files.
