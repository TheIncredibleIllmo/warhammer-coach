---
role: implementer
level: 2
edit: tools/branches.py, tools/test_branches.py, tools/workspace.py, tools/test_workspace.py, tools/run_task.py, tools/test_run_task.py
read: tools/repos.py, tools/workspace.py, tools/run_task.py, MEMORY.md
verify: python3 -m unittest tools/test_branches.py && python3 -m unittest tools/test_workspace.py && python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_branches.py) -ge 12 ] && [ $(wc -l < tools/branches.py) -le 150 ] && grep -q "branches" tools/run_task.py && grep -q "\-\-agent" tools/workspace.py
---
No agent may work on an old or broken branch. On 2026-12-30 the local `main` was up to 20 commits behind in all five repos, 30 finished branches were still around, and one branch followed `origin/main`, so that a plain push would have aimed at `main`.

**The rule**

- A branch is called `<owner>/<topic>`. Owners: `claude`, `agy` (Antigravity), `copilot`, `gemma`. The topic has small letters, digits and `-`.
- It starts from the newest `origin/main`, or from a branch of `claude/` that was named on purpose and contains the newest `origin/main`.
- When another agent takes over, the branch gets that agent's prefix.

**1. `tools/branches.py check [<repo> ...]`** looks at the branch that is checked out in each repo (default: all). It fetches first. When that fails it says so and uses what it knows. It prints one line for each problem, with the command that repairs it, and exits with 1:

- no branch (detached), or `main` itself
- an unfinished merge, rebase, cherry-pick, revert or bisect
- files with conflicts
- a name that breaks the rule
- it does not contain the newest `origin/main`: how many commits are missing
- it follows a branch with another name, such as `origin/main`
- it follows a branch that is gone from GitHub: it was merged, so start a new one
- objects are missing or damaged (`git rev-list --objects --quiet <branch>` fails)

**2. `tools/branches.py clean`** lists local branches whose commits are all in `origin/main`. With `--yes` it deletes them with `git branch -d`, after a look that they are not checked out in any worktree and are not `main`. A branch with commits of its own is named with their number and never deleted. It never touches GitHub. It does not work on the memory of `origin/main` when the fetch failed.

**3. `tools/workspace.py add <name> --agent <owner> [--from <branch>]`** names the branches `<owner>/<name>`. It fetches, then starts from `origin/main`, or from `--from` in the repos that have this branch (it must pass the same rule: from `claude/`, containing the newest `origin/main`). The new branch follows nothing (`--no-track`). `--at` stays. `list` and `remove` find the branch from the worktree itself, no longer from the name of the folder. `workspace.py handover <name> <owner>` renames the branches of a copy.

**4. `tools/run_task.py`** checks the repos of its task the same way, inside the lane and before anything else. A problem means "Not started." with the lines of the check, exit code 2, nothing in the ledger. A folder without a remote `origin` is only checked for unfinished work, conflicts and damage, so that the tests that exist keep passing unchanged.

- Never print an address of a remote: it can hold a password.
- Write the tests first, with small temporary repos and a local folder as `origin`. No network.
- Standard library only, at most 3 parameters per function. Fetch the repos side by side.
