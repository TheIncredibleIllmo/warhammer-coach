---
role: implementer
level: 2
edit: tools/usage.py, tools/test_drift.py
read: tools/usage.py, tools/test_run_task.py, MEMORY.md
verify: python3 -m unittest tools/test_drift.py && python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_drift.py) -ge 8 ] && grep -q "def drift" tools/usage.py
---
Agents get worse without anybody noticing: a new model, a longer rule file, unclear tasks. `tools/usage.py drift` shows it early. All numbers come from the ledger; nothing is estimated.

1. One table, one row for each tool (gemma, antigravity, copilot, claude) with scripted runs: `Tool | Runs judged | First try, last 10 | First try before | Tokens per pass, last 10 | Tokens per pass before | State`.
   - Only judged runs count (`passed` is not None), in the order of `at`. "Last 10" are the newest 10, "before" is everything older.
   - First try: the share of runs that passed with `tries` equal to 1. Runs without `tries` in the ledger are old: use `sessions` for them.
   - Tokens per pass: the function `per_pass(runs, cached=True)` that exists. Without a pass: `no pass yet`.
2. State:
   - `alarm`: at least 10 judged runs and first try under 60% in the last 10, or tokens per pass more than twice the number before (only when there are at least 10 runs before).
   - `too few runs`: fewer than 10 judged runs.
   - `ok`: everything else.
   For an alarm the row says which of the two rules broke, in words: `alarm: first try 50%` or `alarm: tokens x2.4`. Both can be there.
3. Under the table one line for the coordinator: how many runs were lost because the check itself was wrong (`stopped` is `check was wrong`), in the last 20 scripted runs and in all.
4. The command exits with 1 when there is an alarm, else with 0. An empty ledger prints `No scripted runs yet.` and exits with 0.
5. The existing `report` stays as it is. Add `drift` to the docstring at the top of the file.

- Write the tests first in the new file `tools/test_drift.py`. Import the helper class with `from test_run_task import ToolTests` after `sys.path.insert(0, <folder of the test>)`, but do not let its tests run twice: import the module, not the test classes with tests.
- Cover: exactly 60% is no alarm, 9 runs are too few, both alarms at once, runs that are not judged, an old run without `tries`, an empty ledger, the exit codes.
- Standard library only, at most 3 parameters per function. Change no other file.
