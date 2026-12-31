# Token control

Codex is [replacing Copilot](orchestration.md#from-copilot-to-codex): what this page says about Codex works once its runner is built.

The runner chooses a level unless one is specified, applies its limits, and records the run.

```mermaid
flowchart TB
  task[docs/tasks/name.md] --> route{Automatic routing}
  route -->|small enough| one[Level 1: gemma4:12b]
  route -->|larger or low pass rate| two[Level 2: Antigravity, Codex or Sonnet]
  task -->|level 3 selected| three[Level 3: Claude Opus]
  one -->|checks fail, tries remain| two
  one -->|no tries remain or interrupted| note
  two & three -->|stopped without passing| note[Handoff note] --> claude[Claude Code takes it over]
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
| Only see where it would go | `tools/run_task.py docs/tasks/<name>.md --check-only` |
| Choose the level or tool | `tools/run_task.py docs/tasks/<name>.md --level 1`, `--level 2`, `--level 3`, or `--tool antigravity`, `--tool codex`, `--tool claude` |
| Change Gemma's window or the level 2/3 fresh-token budget | `tools/run_task.py docs/tasks/<name>.md --window <tokens>` or `--budget <tokens>` |
| Say how the job is done | `role: tester` in the header of the task. Roles are in `.agents/roles/` |
| See the numbers | `tools/usage.py report` |
| Checks passed but the work is weak | `tools/usage.py reject <name>` |
| The check itself was wrong | `tools/usage.py void <name>` |

## Levels and limits
| Level | Tool | For | Limits |
| :-: | :--- | :--- | :--- |
| 1 | `gemma4:12b` in Cline | One file | 10K-token task, new session at 24K, 4 sessions, 10 minutes each |
| 2 | Antigravity, Codex, or Claude Sonnet | A slice or component from a spec | 3 sessions, 300K tokens, 15 minutes together |
| 3 | Claude Opus | When the task, role or `--level` selects it | 3 sessions, 400K tokens, 20 minutes together |

- Budgets count fresh tokens: in plus out, without cached ones.
- Antigravity and Claude budgets are checked during a session, so a run can exceed its budget. Codex reports tokens at the end of a run, so the token budget cannot stop a session; the time limit does.
- `--level` overrides the task and role; `--tool` selects level 2 when no `--level` is given. Otherwise the task level wins over the role. Without either, Gemma gets a fitting task unless its last 20 judged runs include at least 10 and pass below 50%.
- Level 2 goes to the installed Antigravity or Codex with fewer judged runs for that role. After 10 each, it uses fewer fresh tokens per passed task. Sonnet is the fallback when neither is installed, or can be chosen with `--tool claude`.
- A level 2 or 3 run that writes nothing stops without escalation. A budget or interruption also stops early.
- For tries, escalation and the handoff, see [Three tries](orchestration.md#three-tries). A Gemma session stopped at its window limit does not count as a try, but still counts toward its four sessions.

## What is logged
One line per tool and task, or per session and model, in `.usage/runs.jsonl`. It is git-ignored and stays on this computer.

Tool, model, task name, role, level, tokens in, cached and out, seconds, sessions, passed, why it stopped, where it moved, session ids. **Never** prompts, file contents, command output or secrets.

| Source | Where the numbers come from |
| :--- | :--- |
| Gemma | Usage events printed by Cline. Ollama does not report cached tokens, so they show as 0 |
| Antigravity | Token counts in its local transcript, per model call |
| Codex | The `usage` of each finished turn in its JSON output |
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
