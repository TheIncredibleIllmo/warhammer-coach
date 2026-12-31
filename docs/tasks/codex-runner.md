---
role: implementer
level: 2
edit: tools/run_task.py, tools/usage.py, tools/branches.py, tools/canaries.py
read: tools/test_run_task.py, tools/test_canaries.py, tools/test_workspace.py
verify: python3 -m unittest discover tools
---
Codex CLI replaces GitHub Copilot's command line as a level 2 tool. Do not change any test. Do not run `codex`.

`tools/run_task.py`
- Remove everything about Copilot. Add `CODEX = Runner("codex", 2, os.environ.get("COACH_CODEX_MODEL", "gpt-6.2-sol"), sessions=3, seconds=900, budget=300_000)`, used where `COPILOT` was.
- Command, from `CODEX_BIN` or `codex`: `exec --json --ignore-user-config --sandbox workspace-write --dangerously-bypass-hook-trust`, then `-c` values: `model_reasoning_effort="medium"`, and one per event `PreToolUse` (`pre`, timeout 10) and `PostToolUse` (`post`, timeout 90), in TOML: `hooks.PreToolUse=[{hooks=[{type="command",command="python3 <ROOT>/.agents/hooks/agent_hook.py codex pre",timeout=10}]}]`. Then `--model`. The prompt is last, without `-p` (a profile for Codex).
- Comment why: personal settings cost tokens and connectors; hooks on the command line run without trusting the folder, which every copy would need.
- Live output: `thread.started` has `thread_id`. Each `turn.completed` has `usage`: in = `input_tokens` minus `cached_input_tokens`, cached = `cached_input_tokens`, out = `output_tokens`. Add the turns. Skip a usage that is missing or not whole numbers.
- Quota used up: `turn.failed` (`error.message`) or `error` (`message`) whose text has "usage limit" or "quota". An `item.completed` of type error is only a warning. Never print or log the message.
- Update the text at the top.

`tools/usage.py`: `codex` joins the tool lists. Keep `copilot` there: old records stay in the report.

`tools/branches.py`: add `codex` to the owners, keep `copilot`.

`tools/canaries.py`: `codex` takes the place of `copilot`.

At most 3 parameters per function. Standard library only. Match the style of the files.
