---
role: documenter
level: 1
edit: docs/token-control.md
read: docs/tasks/token-doc-tries.md
verify: python3 -c "s=open('docs/token-control.md').read(); need=['Copilot','three tries','Claude Code takes it over','run_tasks.py','credits','4 sessions']; bad=['A task moves up one level only when its checks fail. Reaching','Level 2 starts with Antigravity because','two -->|checks fail| three','3 sessions, 10 minutes']; missing=[n for n in need if n not in s]; left=[b for b in bad if b in s]; print('Missing:',missing,'Still there:',left); raise SystemExit(bool(missing or left))"
---
Update `docs/token-control.md`. Change only what is listed here, and keep everything else as it is.

1. In the drawing, replace the text `Level 2: Antigravity or Claude Sonnet` with `Level 2: Antigravity or Copilot`.
2. In the drawing, replace the line `  two -->|checks fail| three` with `  two -->|three tries used| claude[Claude Code takes it over]`.
3. In the table under `## Commands`, add this row after the row `Run a task`:
   `| Run several, side by side where they cannot disturb each other | tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md |` (put the command in backticks like the other rows)
4. In the table under `## Levels and limits`, level 1: replace `3 sessions, 10 minutes each` with `4 sessions, 10 minutes each`.
5. In the same table, level 2: replace `Antigravity, or Claude Sonnet` with `Antigravity or Copilot (GPT Terra 6.1, medium)`, and `2 sessions` with `3 sessions`. Level 3: replace `2 sessions` with `3 sessions`, and `Design, schema, hard bugs, final review` with `Only when a task says so`.
6. Replace the whole point that starts with `- Level 2 starts with Antigravity because` with:
   `- Level 2 goes to whichever of Antigravity and Copilot has fewer judged runs for that role. After 10 runs each, to the one with fewer tokens per passed task. Claude Sonnet only works when neither is installed.`
7. Replace the whole point that starts with `- A task moves up one level only when its checks fail.` with:
   `- A task gets three tries: two with the first tool, the last one with a stronger or another tool. Then Claude Code takes it over from the handoff note. A budget that runs out stops it at once: the task is too big or unclear, and another tool would hide that.`
8. In the table of `## What is logged` that starts with `| Source |`, add this row after `Antigravity`:
   `| Copilot | The usage file it writes at the end, with its credits. An interrupted run shows 0 |`
