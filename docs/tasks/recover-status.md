---
role: implementer
level: 2
edit: tools/recover.py, tools/test_recover.py
read: tools/claims.py, tools/workspace.py, tools/repos.py, tools/run_tasks.py
verify: test -f tools/test_recover.py && python3 -m unittest discover -s tools -p test_recover.py && python3 tools/recover.py
---
A new tool `tools/recover.py`: after a closed session or a crash, one command shows what was left behind.
It changes nothing, deletes nothing and stops no program.

It prints these sections, each with a heading, and "none" when empty:
1. Claimed files, with owner and age (from `claims`).
2. Repos where a task is running now (the ones `run_tasks.free()` does not return).
3. Copies made by `workspace.py` (reuse its list).
4. Hand-over notes `.gemma/*.handoff.md`, newest first, with their age. Show the 5 newest.
5. Uncommitted files, per repo (`repos.changed()`).
6. Agents without quota and until when (`run_task.off_tools()`).

The last line is `Nothing was changed.` Exit 0.

Reuse the existing functions; do not copy their logic. At most 3 parameters per function. Plain, short code.

Tests use a temporary folder through `COACH_ROOT` or by patching module constants, never the real project.
Cover: everything empty, and one claim, one hand-over note and one agent without quota.
