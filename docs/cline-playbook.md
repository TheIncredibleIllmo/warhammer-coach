# Working with Cline and Gemma

`gemma4:12b` runs locally with a 32K token window. That window holds everything: Cline's own instructions, `AGENTS.md`, every file read, every answer. When it fills up the model forgets the task. So it never gets that far.

## The budget
| Part | Tokens | How it is kept |
| :--- | :-: | :--- |
| Cline and `AGENTS.md` | about 6K | `AGENTS.md` stays under one page |
| Task text and files | 10K at most | `gemma.py` refuses bigger tasks |
| Work: thinking, edits | about 8K | New session at 24K |
| Reserve for the last answer | 8K | Never used on purpose |

Measured on 2026-12-29: a one-file story task peaked at 12.5K tokens and took 80 seconds.

## The rule
**One task, one file, one session.** State lives in files, never in the conversation.

```mermaid
flowchart TB
  task[docs/tasks/name.md] --> fits{Fits the budget?}
  fits -->|no| split[Split it, or give it to Antigravity]
  fits -->|yes| run[New Cline session]
  run --> watch{Tokens reach 24K?}
  watch -->|yes| stop[Stop the session] --> handoff
  watch -->|no, it finished| undo[Undo changes to other files]
  undo --> check{Check passes?}
  check -->|yes| done[Ready for review]
  check -->|no| handoff[Handoff: task, diff so far, last error]
  handoff --> tries{Three sessions used?}
  tries -->|no| run
  tries -->|yes| up[Handoff note for Antigravity]
```

## Run a task
```bash
tools/gemma.py docs/tasks/<name>.md --check-only   # is it small enough?
tools/gemma.py docs/tasks/<name>.md
```

Do not edit files in the same folder while it runs: it undoes changes outside its own file. Copies are kept in `.gemma/strays/`.

## Write a task it can solve
```
---
edit: UI/src/features/home/FormatList.stories.tsx
read: UI/src/features/home/FormatList.tsx, UI/src/components/FactList.stories.tsx
verify: cd UI && npx tsc --noEmit && npx vitest run --project storybook src/features/home/FormatList.stories.tsx
---
What to create, which file to copy the pattern from, exact names and expected values.
```

- One file to edit, three to read at most. Always include one good example.
- Give exact names, imports and values. If you would say "decide" or "improve", it is not a Gemma task.
- `verify` is a command that fails when the work is wrong.

## When something goes wrong
| Sign | Do |
| :--- | :--- |
| "Too big" | Split by file, or point to a smaller example |
| Three sessions, same error | The task lacks a fact. Add it, or give it to Antigravity with the handoff note |
| It edits other files | Already undone. Name the file more clearly in the task |
| Slow or stuck | A session ends after 5 minutes. Check `ollama ps` shows 32768 context and 100% GPU |
| Used by hand in Cline | Start a new task at 24K tokens and paste the task file again |
