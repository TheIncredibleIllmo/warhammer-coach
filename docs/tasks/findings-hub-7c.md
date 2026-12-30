---
role: implementer
level: 2
edit: .agents/hooks/agent_hook.py, tools/claims.py, tools/test_agent_hook.py
verify: python3 -m unittest tools/test_agent_hook.py > .gemma/hub1.log 2>&1 || { cat .gemma/hub1.log; exit 1; }
---
A finding from the review: the guard only knows git followed directly by its command, or by `-C <folder>`. With other global options in between, such as `--no-pager`, `-c name=value`, `--git-dir=x`, or several of them, nothing in `DENY` matches, and neither do `PUSH`, `COMMIT` or `SWEEPS` in `claims.py`.

Let all of them allow any number of global options before the command. Write that part of the pattern once and use it in both files, so they cannot drift apart. `claims.py` still needs the folder after `-C` to know which repo is meant; with two of them, or with `--git-dir` or `--work-tree`, it cannot know, and then all claims count, as for other unclear cases.

Tests that fail without the fix: skipping the commit check, a hard reset, a forced push and a stash, each with options in between; a harmless command with the same options stays allowed.
