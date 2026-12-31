---
role: implementer
level: 2
edit: tools/run_task.py, tools/test_run_task.py
read: tools/run_task.py
verify: grep -q "def test_no_sonnet_when_quota_is_used_up" tools/test_run_task.py && python3 -m unittest discover -s tools -p test_run_task.py
---
Today `second_level` returns the Claude Sonnet runner whenever no Antigravity or Copilot is available, also
when they are installed and only out of quota. That spends the owner's Claude subscription without a choice.

New behavior:
- Installed but out of quota (in `off_tools()`), and no other level 2 tool left: `second_level` returns None.
- Neither of the two installed: still Sonnet, as today.
- `--tool claude` still picks Sonnet.

When there is no runner, the run ends cleanly: it prints a line with `Claude Code takes over.`, exits with a
failure code, and writes nothing to the token ledger that `tools/usage.py report` could not read.

Add the test `test_no_sonnet_when_quota_is_used_up` and one that keeps Sonnet when nothing is installed,
in the style of the existing tests. Change no other behavior. Update the module docstring only if it is now wrong.
