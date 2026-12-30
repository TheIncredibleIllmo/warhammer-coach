---
level: 2
edit: tools/claims.py, tools/run_task.py
read: tools/test_run_task.py
verify: python3 -m unittest discover tools
---
Fix a bug. Do not change any test.

Two tasks run at the same time on different files. The first one finishes and releases its claims. When the second one ends, `undo_strays` in `tools/run_task.py` no longer sees those claims, takes the first one's finished files for its own strays, and removes them.

`test_work_another_agent_finished_during_the_run_is_not_undone` fails because of it.

- `release()` in `tools/claims.py` also remembers what it released in `.gemma/released.json`: `{name: {"owner": ..., "at": time.time()}}`. Write it inside the same lock as the claims. Forget entries older than one hour. A missing or broken file counts as empty.
- Add one function to `tools/claims.py` that returns the names other owners hold now or have released since a given time.
- `undo_strays` uses it with the start time of the session, taken **before** the model starts. Files released before that moment are not protected.
- At most 3 parameters per function. Standard library only. Match the style of the files. A short comment only where the reason is not obvious.
