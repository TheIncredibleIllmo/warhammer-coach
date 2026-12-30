# Token control

Every task starts at the cheapest model likely to pass it, runs inside a budget, and leaves a measured record.

```mermaid
flowchart TB
  task[docs/tasks/name.md] --> route{One file, 3 reads at most,<br/>under 10K tokens?}
  route -->|yes| one[Level 1: gemma4:12b]
  route -->|no| two[Level 2: Antigravity or Copilot]
  route -->|level: 3 in the task| three[Level 3: Claude Opus]
  one -->|checks fail| two
  two -->|three tries used| claude[Claude Code takes it over]
  two -->|budget reached| note[Handoff note, stop]
  three -->|checks fail or budget reached| note
  one & two & three -->|checks pass| review[Review]
  review -->|not good enough| reject[usage.py reject]
  one & two & three -.-> ledger[(.usage/runs.jsonl)]
  live[Interactive sessions] -. end-of-session hook .-> ledger
  ledger --> report[usage.py report]
  report -. after 10 runs .-> route
```

## Commands
| Do | Run |
| :--- | :--- |
| Run a task | `tools/run_task.py docs/tasks/<name>.md` |
| Run several, side by side where they cannot disturb each other | `tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md` |
| Only see where it would go | add `--check-only` |
| Choose the level or tool | `--level 3`, `--tool claude` |
| Say how the job is done | `role: tester` in the header of the task. Roles are in `.agents/roles/` |
| See the numbers | `tools/usage.py report` |
| Checks passed but the work is weak | `tools/usage.py reject <name>` |
| The check itself was wrong | `tools/usage.py void <name>` |

## Levels and limits
| Level | Tool | For | Limits |
| :-: | :--- | :--- | :--- |
| 1 | `gemma4:12b` in Cline | One file | 10K-token task, new session at 24K, 4 sessions, 10 minutes each |
| 2 | Antigravity or Copilot (GPT Terra 6.1, medium) | A slice or component from a spec | 3 sessions, 300K tokens, 15 minutes together |
| 3 | Claude Opus | Only when a task says so | 3 sessions, 400K tokens, 20 minutes together |

- Budgets count fresh tokens: in plus out, without cached ones.
- A budget is checked after each model call, so a run can end slightly above it.
- Level 2 goes to whichever of Antigravity and Copilot has fewer judged runs for that role. After 10 runs each, to the one with fewer tokens per passed task. Claude Sonnet only works when neither is installed.
- A run that writes nothing stops too: that is a denied permission or an outage, and a bigger model would hit the same wall.
- A task gets three tries: two with the first tool, the last one with a stronger or another tool. Then Claude Code takes it over from the handoff note. A budget that runs out stops it at once: the task is too big or unclear, and another tool would hide that.

## What is logged
One line per tool and task, or per session and model, in `.usage/runs.jsonl`. It is git-ignored and stays on this computer.

Tool, model, task name, role, level, tokens in, cached and out, seconds, sessions, passed, why it stopped, where it moved, session ids. **Never** prompts, file contents, command output or secrets.

| Source | Where the numbers come from |
| :--- | :--- |
| Gemma | Usage events printed by Cline. Ollama does not report cached tokens, so they show as 0 |
| Antigravity | Token counts in its local transcript, per model call |
| Copilot | The usage file it writes at the end, with its credits. An interrupted run shows 0 |
| Claude Code | Token counts in its local transcript, subagents included. Writing the cache counts as in |

Nothing is estimated. The size check before a Gemma task is an estimate, so it is used to refuse a task and never logged.

Interactive sessions are recorded by a `SessionEnd` hook in Claude Code. Antigravity has no such event, so its `Stop` hook updates the session after every turn. `report` also picks up Claude sessions that crashed before their hook ran. They have no pass or fail, and their time includes the time you were away.

**Not covered:** Cline used by hand. Sessions in other folders.

## Reading the report
**Tokens per passed task** is the number to lower. It counts failed runs too, so a cheap model that fails often looks as expensive as it is.

**Roles** shows the same numbers for each role and tool: who is good at what. Runs without a role show as `none`.

| You see | Do |
| :--- | :--- |
| Low pass rate at level 1 | Clearer tasks, one better example. Below 50% after 10 runs, tasks start at level 2 by themselves |
| High tokens at level 2 | Smaller specs. Name the files to read |
| Many sessions per run | The task is too big |
| Frequent rejections | The checks are too weak. Improve `verify` first |

## Habits that save tokens
- `AGENTS.md` stays under one page. Every session of every tool pays for it.
- Detail lives in skills, loaded only when needed.
- Hooks and the runner pass on only the failing lines of a check (`tools/trim.py`).
- Scripted Claude runs skip personal plugins and connectors. Measured on 2026-12-29: 19K tokens before the first word instead of 35K.
- Read local docs first. Fetch a web page only when the answer is not in the repo, and ask for the one fact you need.
- Start a new session for a new task. A long conversation is sent again with every message.
