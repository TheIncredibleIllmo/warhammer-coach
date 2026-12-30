---
role: documenter
edit: docs/token-control.md
read: .agents/roles/tester.md
verify: grep -q 'role: tester' docs/token-control.md && grep -q '`## Roles`\|\*\*Roles\*\*' docs/token-control.md && test $(git diff --numstat docs/token-control.md | cut -f2) -le 2
---
Make exactly three small additions to the page. Keep every other line as it is.

1. In the table under `## Commands`, after the row `Choose the level or tool`, add this row:
   `| Say how the job is done | `role: tester` in the header of the task. Roles are in `.agents/roles/` |`
2. In the sentence under `## What is logged` that starts with `Tool, model, task name, level`, insert `role, ` after `task name, `.
3. Under `## Reading the report`, before the table, add one paragraph:
   `**Roles** shows the same numbers for each role and tool: who is good at what. Runs without a role show as `none`.`
