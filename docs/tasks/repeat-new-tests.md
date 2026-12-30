---
role: implementer
level: 2
edit: tools/run_task.py, tools/test_run_task.py, .agents/skills/write-task/SKILL.md
read: tools/run_task.py, tools/test_run_task.py, MEMORY.md
verify: python3 -m unittest tools/test_run_task.py && [ $(grep -c "def test_" tools/test_run_task.py) -ge 66 ] && grep -q "repeat" tools/run_task.py && grep -q "repeat:" .agents/skills/write-task/SKILL.md
---
A new test passed once and failed at random later: the dice in it were random. The runner has to catch that before the work counts as passed.

1. When `verify` passes and the session changed at least one test file, the runner runs the check 4 more times, one after the other: 5 passes in all. It stops at the first failure.
2. A test file is one with a name like `test_*.py`, `*.test.ts`, `*.test.tsx`, `*.spec.ts` or `*Tests.cs`. Only files that this task changed count, compared with the state before the first session.
3. A task may have a line `repeat: <command>` in its header, next to `verify:`. Then this command is run 4 times instead of `verify`: only the new tests, without the slow rest. It is optional. An empty one is an error of the task, like an empty `verify`.
4. A failure in a repeated run is a failed check. The agent gets its output for the next try like any other, with this line in front: `Passed at first, then failed in run <n> of 5: the test depends on chance or on time.`
5. When all pass, print `The new tests passed 5 times.` Without a changed test file nothing is repeated and nothing is printed.
6. In the `write-task` skill add `repeat:` to the example header, and one line that says when to use it.

- Write the tests first. Cover: a check that fails only in its third run, a task without a test file (the check runs once), `repeat:` used instead of `verify`, an empty `repeat:`.
- A test counts the runs with a file that the check writes to. No sleeping.
- The tests that exist stay as they are.
- Standard library only, at most 3 parameters per function.
