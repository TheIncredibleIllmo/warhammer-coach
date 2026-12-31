# Working with Cline and Gemma

`gemma4:12b` runs locally with a 32K token window. That window holds everything: Cline's own instructions, `AGENTS.md`, every file read, every answer. When it fills up the model forgets the task. So it never gets that far.

How well it does: [gemma-report.md](gemma-report.md).

## The budget
| Part | Tokens | How it is kept |
| :--- | :-: | :--- |
| Cline and `AGENTS.md` | about 6K | `AGENTS.md` stays under one page |
| Task text and files | 10K at most | `run_task.py` refuses bigger tasks |
| Work: thinking, edits | about 8K | New session at 24K |
| Reserve for the last answer | 8K | Never used on purpose |

Measured on 2026-12-29: a one-file story task peaked at 12.5K tokens and took 80 seconds. With the limit forced down to 8K, a task was stopped twice, handed over once, and still finished.

## The rule
**One task, one file.** State lives in files, never in the conversation. Gemma can use up to four sessions.

```mermaid
flowchart TB
  task[docs/tasks/name.md] --> fits{Fits the budget?}
  fits -->|no| split[Split it, or give it to Antigravity or Codex]
  fits -->|yes| run[New Cline session]
  run -->|interrupted| claude[Claude Code takes over]
  run --> watch{Tokens reach 24K?}
  watch -->|yes| stop[Stop the session] --> undo
  watch -->|no, it finished| undo[Undo changes to other files]
  undo --> check{Check passes?}
  check -->|yes| done[Ready for review]
  check -->|no| handoff[Handoff: task, diff so far, last error]
  handoff --> tries{Tries and sessions left?}
  tries -->|yes| run
  tries -->|no| up[Level 2 takes over]
```

## Run a task
```bash
tools/run_task.py docs/tasks/<name>.md --check-only   # is it small enough?
tools/run_task.py docs/tasks/<name>.md
```

Other agents can keep working on their claimed files outside the task (see [orchestration.md](orchestration.md)). Unclaimed changes outside the task in the same repo may be undone; copies are kept in `.gemma/strays/`. New files that git does not know, and files committed during the run, are never touched: the runner names the new ones.

## Write a task it can solve
```
---
edit: UI/src/features/home/FormatList.stories.tsx
read: UI/src/features/home/FormatList.tsx, UI/src/components/FactList.stories.tsx
verify: cd UI && npx tsc --noEmit && npx vitest run --project storybook src/features/home/FormatList.stories.tsx
---
What to create, which file to copy the pattern from, exact names and expected values.
```

- One file to edit, three to read at most. A new file, or one edit in one place: every extra edit sends everything again. Always include one good example.
- Give exact names, imports and values. If you would say "decide" or "improve", it is not a Gemma task.
- `verify` is a command that fails when the work is wrong.
- Passing checks is not enough. Gemma once wrote a test that could never fail: every example missed required fields. Give the exact shape of test data, and always review.
- For a test, break the code on purpose in a few places and see whether it fails.

## When something goes wrong
| Sign | Do |
| :--- | :--- |
| "Too big" | Split by file, or point to a smaller example |
| Checks keep failing | It moves to level 2 only if a try remains. See [Three tries](orchestration.md#three-tries) |
| It edits other files | Strays are undone except files protected by another claim. Name the file more clearly in the task |
| Slow or stuck | A session ends after 10 minutes. A pipeline on the same Mac can slow it down a lot: look at `Out per second` in the report before you blame the model. Check `ollama ps` shows 32768 context and 100% GPU |
| Used by hand in Cline | Start a new task at 24K tokens and paste the task file again |
