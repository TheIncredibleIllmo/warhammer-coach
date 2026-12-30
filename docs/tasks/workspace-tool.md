---
role: implementer
level: 2
edit: tools/workspace.py, tools/test_workspace.py
read: tools/repos.py, tools/setup.sh, tools/test_stack.py, MEMORY.md
verify: python3 -m unittest tools/test_workspace.py && [ $(grep -c "def test_" tools/test_workspace.py) -ge 8 ] && [ $(wc -l < tools/workspace.py) -le 150 ]
---
Agents share one folder today, so only one can work in a repo, and one agent's half-done work breaks the checks of another. Build a small tool that gives a task its own copy of the project.

`tools/workspace.py add <name> [--at <repo>=<commit> ...]` creates `<parent of the project>/warhammer-coach-work/<name>` and prints its path:

1. The shared repo is a `git worktree` there, on a new branch `work/<name>`, from the commit the project folder is on now. `API`, `UI`, `e2e` and `extractor` are worktrees of their own repos at the same places inside it, each on a branch `work/<name>`. `--at` picks another commit for one repo (`hub` for the shared one).
2. Only committed work is copied. When a repo of the project folder has uncommitted changes, name it in one line and go on: the files stay where they are, untouched.
3. `node_modules` of `UI` and `e2e` are copied with `cp -Rc` (instant and without extra space on this Mac), with a plain copy when that fails. A missing one is skipped with a line that says so.
4. Private data is never copied: `extractor/data` and `.env*` are left out and named.

`tools/workspace.py list` shows every copy: name, age, and for each repo the number of commits and uncommitted files it has.

`tools/workspace.py remove <name>` removes the worktrees and the branches. It refuses, and says what would be lost, when a repo in it has uncommitted files or commits that are on no other branch. There is no option to force it.

- A name is letters, digits and `-` only. An existing name is refused. When `add` fails halfway, what it made so far is taken away again, and nothing else.
- Never touch the branch, the files or the stash of the project folder.
- The tests use small temporary repos made by the test, no network, and `COACH_ROOT` for the project folder.
- Standard library only, at most 3 parameters per function, at most 150 lines. Write the tests first.
