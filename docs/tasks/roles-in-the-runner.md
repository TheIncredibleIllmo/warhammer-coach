---
level: 2
edit: tools/run_task.py, tools/usage.py
read: tools/test_run_task.py, .agents/roles/tester.md, .agents/roles/reviewer.md
verify: python3 -m unittest discover tools
---
Let a task name a role. The role files are in `.agents/roles/<name>.md`: a header between `---` lines, then the text. Do not change any test. Four new tests fail until this is done; they give the exact messages.

`tools/run_task.py`
- A task header may have `role: <name>`. `load()` reads it.
- The text of the role, without its header, comes first in the prompt, before the task text. It counts in `estimate()`.
- `route()`: the level in the task wins, then `level` in the role's header ("set by the role implementer"), then the size as today.
- An unknown role stops the program and lists the known ones in alphabetical order. A role whose header has `tools` without `Edit` or `Write` stops with "<name> may not edit files". Both before anything is claimed, also with `--check-only`.
- The record for the ledger gets `role`: the name, or `None`.
- Reading a header is needed twice now: put it in one small function.
- Mention `role` in the text at the top of the file.

`tools/usage.py`
- `report` gets a section `## Roles` after the paragraph below the tasks table: Role, Tool, Runs, Pass rate, Tokens per passed task, Average time. Only scripted runs. Old records have no role: show `none`. Reuse the functions that are there.

At most 3 parameters per function. Standard library only. Match the style of the files.
