---
role: implementer
level: 2
edit: tools/run_task.py, tools/test_run_task.py
read: tools/repos.py, tools/claims.py
verify: python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_run_task.py) -ge 48 ] && ! git diff --quiet -- tools/run_task.py
---
A fault in `tools/run_task.py`. A file has changes when a task starts. While the task runs, Claude Code edits that file and commits it. When the task ends, `undo_strays` sees that the file is "clean" now and writes the old, uncommitted version back. The working copy then loses committed work without a word.

The agents that the runner starts never commit. So a file whose last commit changed during the session was committed by somebody else, and is not ours to undo.

1. Write a failing test first, in the style of the file: `b.py` has an uncommitted change before the task, the fake tool stands in for somebody else, writes a newer text to `b.py` and commits it. After the task `b.py` still has the newer text, and the line of the session does not say "undid".
2. A second test keeps what is right today: `b.py` has an uncommitted change before the task, and the fake tool throws it away with `git checkout -- b.py` without a commit. The change is back after the task.
3. Then fix it. Compare the committed version of the file at the start of the session with the one at its end. A new file that somebody commits during the session counts too.

Keep it small and simple. At most 3 parameters per function. Every test that exists stays as it is.
