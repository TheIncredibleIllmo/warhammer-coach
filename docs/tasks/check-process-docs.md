---
role: documenter
level: 2
edit: docs/orchestration.md, docs/automation.md, docs/token-control.md, docs/cline-playbook.md
read: tools/run_task.py, tools/run_tasks.py, tools/claims.py, tools/usage.py, tools/answer.sh, .agents/hooks/agent_hook.py, CLAUDE.md, .agents/skills/answer-review/SKILL.md
verify: python3 -c "import re,sys,pathlib; bad=[(d,l) for d in ('orchestration','automation','token-control','cline-playbook') for l in re.findall(r'\]\(([^)#h][^)#]*)', pathlib.Path(f'docs/{d}.md').read_text()) if not (pathlib.Path('docs')/l).exists()]; sys.exit(str(bad) if bad else 0)" && grep -q "20" docs/orchestration.md && [ $(git diff --numstat -- docs/orchestration.md docs/automation.md docs/token-control.md docs/cline-playbook.md | awk '{s+=$1} END {print s}') -le 40 ]
---
These four pages describe how our agents work together. The tools changed a lot lately. Compare each statement with the code and correct what is no longer true: tries, tools per level, lanes, commands Copilot may run, claims, what the guard refuses, who owns a claim without a session, commands and their arguments. Do not add what is not in the code, and do not rewrite what is right. At most 40 new lines.

Bring the numbers in the table of `orchestration.md` up to date from this report of 2026-12-30, measured by `tools/usage.py report`:

| Tool | Runs | Pass rate | Tokens per passed task, with cached | Average time |
| :--- | ---: | ---: | ---: | ---: |
| Antigravity | 20 | 94% | 278,617 | 57 s |
| Copilot | 9 | 86% | 327,220 | 107 s |
| Claude Opus as a subprocess | 6 | 50% | 345,543 | 38 s |
| Gemma | 9 | 100% | 90,949 | 203 s |

Say with the numbers that fewer than 10 runs are too few to decide on, and that each tool got different work.
