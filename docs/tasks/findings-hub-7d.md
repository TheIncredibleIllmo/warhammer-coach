---
role: implementer
level: 2
edit: .agents/hooks/agent_hook.py, tools/claims.py, tools/test_agent_hook.py
verify: python3 -m unittest tools/test_agent_hook.py > .gemma/hub1.log 2>&1 || { cat .gemma/hub1.log; exit 1; }
---
Two findings from the review of the guard, and one of our own.

1. `GIT_OPTION` only knows `-C` and `-c` with a space before their value. Git also takes them attached: `git -CUI reset --hard`. Then neither `DENY` nor `SWEEPS` match. Allow both forms, and read the folder from both in `claims.py`.
2. `claims.py` takes the folder after `-C` literally, but `?`, `[` and `{` are patterns the shell replaces: `git -C [AU]I stash` works in `UI`. Any character the shell gives a meaning to makes the folder unclear, and then all claims count.
3. `git switch -q -c new` and `git checkout -q -b new` create a branch and move no files, but are refused, because the flag is only seen directly after the command. Allow other flags before it.

The options before a command are now matched by one pattern. Prefer one general rule over more special cases: when an option is not recognized, treat the command as unclear and be careful, instead of letting it pass.

One test for each that fails without the fix, and the harmless forms stay allowed.
