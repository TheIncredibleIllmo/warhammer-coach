---
role: implementer
level: 2
edit: tools/run_task.py, tools/test_run_task.py
read: tools/run_task.py, tools/usage.py
verify: python3 -m unittest tools/test_run_task.py && python3 -c "import sys; sys.path.insert(0,'tools'); import run_task" && [ $(grep -c "def test_" tools/test_run_task.py) -ge 55 ] && grep -q "quota" tools/run_task.py
---
On 2026-12-30 Copilot had used up its monthly quota. The runner logged "finished, 0 tokens, checks failed", counted a try, and moved on without telling anybody. An agent without quota stays off: the owner never pays for more.

Copilot's JSON output then has a line like this, and the program ends with code 1:

`{"type":"session.error","data":{"errorType":"quota","errorCode":"quota_exceeded","statusCode":402,"message":"..."}}`

1. A session with such a line ends as "quota used up". It is not a try, and it does not count against the tool in the ledger (like a check that was wrong).
2. A session that ends by itself with no tokens and no change to a file "did not start". It is not a try either. The same tool is not started again for this task.
3. In both cases the next available tool of level 2 takes over with all the tries that are left. When no tool is left, Claude Code takes over, as today.
4. A tool with a used-up quota is remembered in `.gemma/off.json` (tool and time only). `run_task.py` does not choose it for the next 24 hours, also not when it was asked for with `--tool`: it says so and takes the other one. After 24 hours it may try again.
5. Say it in one clear line of output, for example: `copilot is off: its quota is used up. Next try after <time>. antigravity takes over.`
6. Never print or save the message of the tool: it can hold private data.

Write the tests first, with the fake tools the file already uses. A broken `.gemma/off.json` stops nothing. Keep it simple: at most 3 parameters per function, no new file in `tools/`. Tests that exist stay as they are.
