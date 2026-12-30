---
role: implementer
level: 2
edit: tools/run_task.py, tools/test_run_task.py, .agents/skills/write-task/SKILL.md
read: tools/run_task.py, MEMORY.md
verify: python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_run_task.py) -ge 60 ] && ! git diff --quiet -- .agents/skills/write-task/SKILL.md
---
13 of 84 runs failed because the check of the task was wrong, not the agent. The skill `write-task` says "try the check on the empty work first", and it was still skipped. The runner has to do it.

1. Before the first session of a task, inside its lane, `run_task.py` runs `verify` once on the untouched files.
2. If the check passes, nothing is started: "Not started. The check passes before any work is done, so it proves nothing." No try, nothing in the ledger, exit code 2.
3. If the check cannot run at all (exit code 126 or 127, or the shell reports a syntax error), nothing is started either, and the first lines of its output are shown.
4. If it fails, the task starts. Print one line with the first line of the failure, 160 characters at most, so that Claude Code sees at once whether it fails for the right reason: `The check fails now, as it should: ...`
5. `--no-first-check` skips it, for a task that goes on with half-done work.
6. In `write-task`, replace the sentence about trying the check by one that says what the runner does and what is left to look at.

Write the tests first. Most tests that exist use a check that fails before the work, so they should pass unchanged. Where one does not, change only its setup, not its meaning. Keep it small: at most 3 parameters per function.
