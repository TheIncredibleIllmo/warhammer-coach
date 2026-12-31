---
role: implementer
level: 2
edit: tools/run_tasks.py, tools/test_run_tasks_copies.py
read: tools/run_tasks.py, tools/workspace.py, tools/repos.py
verify: test -f tools/test_run_tasks_copies.py && python3 -m unittest discover -s tools -p 'test_run_tasks*.py'
---
New option `tools/run_tasks.py --copies <task.md> ...`: tasks for the same repo run side by side, because
each gets its own copy of the project.

For each task:
1. Make a copy: `tools/workspace.py add <task file stem> --agent claude`, with `--from <branch>` when the
   project folder is on a `claude/` branch.
2. Run that copy's `tools/run_task.py` with the absolute path of the task file, from inside the copy.
3. Leave the copy in place for review. Commit, merge and remove nothing.

At most 2 tasks run at once; the others wait. When a copy cannot be made, that task reports `not started`
with the reason, and the others still run.

At the end print, per task: passed, failed or not started, and the copy's folder. Exit code as today.

Without `--copies` nothing changes. Update the module docstring with the new line.
Reuse `say`. At most 3 parameters per function. Plain, short code.

Tests must not make real worktrees or call any agent: replace the functions that start processes. Cover:
two tasks for one repo both run, never more than 2 at once, and a failed copy does not stop the others.
