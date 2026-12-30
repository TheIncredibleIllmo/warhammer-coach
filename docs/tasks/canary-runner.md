---
role: implementer
level: 2
edit: tools/canaries.py, tools/test_canaries.py, tools/run_task.py
read: tools/run_task.py, tools/workspace.py, tools/repos.py, tools/usage.py, tools/test_run_task.py, MEMORY.md
verify: python3 -m unittest tools/test_canaries.py && python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_canaries.py) -ge 8 ] && grep -q "canary" tools/run_task.py
---
Canary tasks are small frozen tasks. Every agent gets the same ones again after a change of model, tool or rules, so that we see whether it got better or worse.

**The files** are in `docs/canaries/<name>.md`. They are normal task files with two more header lines: `at: API=<commit>, UI=<commit>` (which commit each repo has, may be missing) and `setup: <command>` (runs in the copy before the agent starts, may be missing).

**1. `tools/run_task.py --canary`**
- skips the check of the branches (a frozen commit is old on purpose), and never gives the task to another tool: the tool that started keeps all its tries.
- writes its record with `kind` set to `canary` instead of `scripted`. All reports and the routing count only `scripted`, so nothing else changes.
- everything else stays: first check, lanes, claims, budget, five runs of new tests.

**2. `tools/canaries.py run --tool <gemma|antigravity|copilot|claude> [<name> ...]`**
- For each canary (default: all; for gemma only those with `level: 1`): make a copy with the functions of `workspace.py`, called `canary-<name>-<tool>`, with the commits of `at:`. Run `setup:` in it. Commit what `setup` changed in every repo of the copy, with the message `Canary setup` and a name and mail given on the command line of git (`-c user.name=canary -c user.email=canary@localhost`), without hooks. Then run `<copy>/tools/run_task.py <file> --canary` with `--tool <tool>`, or `--level 1` for gemma. `COACH_ROOT` is the copy.
- Two canaries at a time at most, gemma one after the other.
- Afterwards remove the copy, whatever the result: it is a test run and holds nothing of value. Only copies whose name starts with `canary-` and that this run made may be removed like that.
- Print one line for each: `<name>: passed on try 1, 35,120 tokens, 48s` or `<name>: failed (<stopped>)`. Exit with 1 when one failed.
- A failing `setup` or copy is `<name>: could not start` with the first line of the reason. It says nothing about the tool and writes nothing to the ledger.

**3. `tools/canaries.py report`**: a table from the ledger, `Canary | Tool | Runs | Passed | First try | Tokens, first run | Tokens, newest run`, tokens with cached ones. Without records: `No canary runs yet.`

- The owners of branches are fixed (`branches.OWNERS`): antigravity is `agy`, the others have their own name.
- Write the tests first, with small temporary repos and fake agents, as `test_run_task.py` does. No network, no real agent.
- Standard library only, at most 3 parameters per function. `tools/canaries.py` can be run directly (`#!/usr/bin/env python3`).
