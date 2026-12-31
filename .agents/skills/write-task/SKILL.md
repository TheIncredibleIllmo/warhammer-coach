---
name: write-task
description: Split a job into tasks for Antigravity, Codex and Gemma, and run them side by side. Use before any work that is more than a few lines.
---

# Write a task

## Split
1. **Contract first.** For a feature across repos, Claude Code writes the types, the empty handler, the texts, the mocks and the failing tests. Then the API and the UI can be built at the same time.
2. **One lane per repo.** Tasks for different repos run side by side, tasks for one repo one after the other. Cut so that every lane has work.
3. **Nobody waits for you.** Before you start on a contract, hand out tasks that need none: missing tests, stories, drawings, docs. Give each lane two tasks, so the next one starts by itself. `tools/run_tasks.py` alone shows the free repos.
4. **One task, one result.** If the text needs "and also", it is two tasks.

| Give to | When |
| :--- | :--- |
| Gemma, Qwen | One new file, or up to three edits in one file, each written out word for word |
| Codex or Antigravity | A slice, a feature or a fix with a failing test. Leave the tool open and the runner picks |
| Nobody: do it yourself | Contracts, schema, rules of the game, changes across repos, anything under ten lines |

Read `MEMORY.md` first: it lists the mistakes that cost a try.

## Write `docs/tasks/<name>.md`
```
---
role: implementer
level: 2
edit: every file it may change, new ones too
read: only the files it needs, and one skill
verify: a command that fails when the work is wrong
repeat: only the new tests, without the slow rest (optional)
---
What the player gets. What exists already. What must not change.
Every decision, made. Edge cases: empty, missing, broken.
```
- `verify` must fail on a broken build: `build && test`, never `build | grep`.
- Use `repeat:` when `verify` is slow: it runs only the new tests 4 more times after `verify` passes when a test file changed.
- A check that cannot see a drawing or a text does not judge it. Say in the task what you will look at.
- The runner tries `verify` on the untouched files first and prints the first line of its failure; look at that line to be sure it fails for the right reason.
- Under 300 words and one group of requirements. More than that: write a second task.
- Nothing private in a task: names of files are fine, their content is not.

## Run
Two tasks for one repo, or a change to `tools/`: `tools/run_tasks.py --copies`, see `docs/orchestration.md#a-copy-per-task`.

`tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md` in the background. Go on with something that touches other files, and claim those first with `tools/claims.py take <file>`.

## After
1. Review with `review-slice`. Look at the page, and try it with real files.
2. Weak work that passed: `tools/usage.py reject <name>`, and make `verify` better. A wrong check: `tools/usage.py void <name>`.
3. After three tries the runner stops. Then do it yourself, starting from `.gemma/<name>.handoff.md`. Never hand the same task out again.
