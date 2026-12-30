# Who does what

Claude Code leads: it plans, reviews and commits. The owner is asked only for the items at the end of this page.

| Agent | Give it | Keep away from |
| :--- | :--- | :--- |
| Claude Code | Specs, schema, hard queries, new screens, review, commits | Boilerplate others can do |
| Antigravity, or Claude Sonnet | One complete API slice or UI feature from a written spec | Changing the design |
| Cline + `gemma4:12b` | One file: a story, a validator test, a text | Anything that needs two files or a decision |

`tools/run_task.py` picks the agent, sets its budget and logs the tokens. See [token-control.md](token-control.md).

## Flow
```mermaid
flowchart TB
  idea[Next item in roadmap.md] --> spec[Claude writes docs/specs/name.md]
  spec --> size{run_task.py:<br/>how big?}
  size -->|one file, no decisions| gemma[Gemma]
  size -->|one slice or feature| agy[Antigravity or Sonnet]
  size -->|crosses parts, or new design| claude[Claude Opus]
  gemma -->|checks fail| agy
  agy -->|checks fail| claude
  agy --> review[Claude: review-slice]
  gemma --> review
  claude --> review
  review -->|findings| fix[Author fixes] --> review
  review -->|clean| commit[Local commit, hooks check again]
  commit --> push{{Owner approves the push}}
```

Only one agent works in a folder at a time. For parallel work, give each its own `git worktree`.

## Prompts
Skills are the slash commands in all three tools.

- **Spec (Claude):** `Write docs/specs/<name>.md for <feature>. No code.`
- **Any task:** write `docs/tasks/<name>.md`, then `tools/run_task.py docs/tasks/<name>.md`
- **By hand in Antigravity:** `/new-slice Implement docs/specs/<name>.md. Change nothing outside it.`
- **Review (Claude):** `/review-slice <name>`

## Hooks
All logic is in `.agents/hooks/agent_hook.py`.

| Check | Claude | Antigravity | Cline CLI | git |
| :--- | :-: | :-: | :-: | :-: |
| Block destructive commands and secrets | yes | yes | yes | no |
| Ask before a push | yes | yes | yes | no |
| Ask before a commit | no, it leads | yes | yes | no |
| Format edited C#, TypeScript and CSS | yes | yes | yes | no |
| Build, lint and test before finishing | yes | yes | `run_task.py` does it | at commit |
| Refuse data files in a commit | no | no | no | yes |
| Log tokens at the end | yes | yes | `run_task.py` does it | no |

These are guard rails, not security. Antigravity ignores a hook that crashes. Cline skips hooks in yolo mode, the default for `cline "prompt"`; `run_task.py` uses `--act`, which keeps them on.

## What needs the owner
- Pushing, because the repo is public.
- Checking rule values that the local files do not cover.
- Accounts, keys, spending or a system password.
