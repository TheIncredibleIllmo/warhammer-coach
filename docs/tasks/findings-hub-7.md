---
role: implementer
level: 2
edit: tools/claims.py, tools/run_task.py, tools/run_tasks.py, tools/tunnel.sh, tools/test_run_task.py, tools/test_agent_hook.py, docs/tasks/copilot-in-the-runner.md
read: .agents/hooks/agent_hook.py
verify: sh -n tools/tunnel.sh && (python3 -m unittest tools/test_agent_hook.py > .gemma/hub1.log 2>&1 & a=$!; python3 -m unittest tools/test_run_task.py > .gemma/hub2.log 2>&1; b=$?; wait $a && [ $b -eq 0 ]) || { cat .gemma/hub1.log .gemma/hub2.log; exit 1; }
---
Findings from the review of our pull request. Fix each one as small as possible. Where it says "test", add one that fails without the fix.

1. `claims.py`, command `take`: without `COACH_OWNER` and `CLAUDE_CODE_SESSION_ID` every caller has the same owner. Then use the process that called: `shell:<parent process id>`. Test: two different callers cannot take the same file.
2. `run_tasks.py`: `results` is keyed by the file's stem, so two tasks with the same name in different folders overwrite each other. Key it by the path. What is printed stays the same.
3. `run_task.py`, `settle_copilot`: a usage file with valid JSON of another shape (`"modelMetrics": []`, `"usage": null`, a text where a number belongs) must leave the counts at zero, like a missing file. Test with two such shapes.
4. `run_task.py`, `run_session`: set `COPILOT_CLI=1` in the environment of a Copilot process, and take it out of the environment for every other tool. Test: the stand-in for Copilot sees it, the one for Antigravity does not, even when the runner itself was started with it.
5. `tunnel.sh`: on a fresh clone `.gemma/` does not exist, so writing the log fails. Create it first.
6. `docs/tasks/copilot-in-the-runner.md` still says Copilot gets no shell. Since then it may run exactly the commands that `COMMANDS["copilot"]` allows, and nothing else. Correct the sentence.
