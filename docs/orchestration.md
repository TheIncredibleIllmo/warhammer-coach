# Who does what

Claude Code leads: it plans, reviews and commits. The owner is asked only for the items at the end of this page.

| Agent | Give it | Keep away from |
| :--- | :--- | :--- |
| Claude Code | Specs, schema, hard queries, new screens, review, commits | Boilerplate others can do |
| Antigravity | One complete API slice or UI feature from a written spec | Changing the design |
| Cline + `gemma4:12b` | One file, through `tools/gemma.py`: a story, a validator test, a text | Anything that needs two files or a decision |

## Flow
```mermaid
flowchart TB
  idea[Next item in roadmap.md] --> spec[Claude writes docs/specs/name.md]
  spec --> size{How big?}
  size -->|one file, no decisions| gemma[tools/gemma.py]
  size -->|one slice or feature| agy[Antigravity]
  size -->|crosses parts, or new design| claude[Claude Code]
  gemma -->|not solved in 3 sessions| agy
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
- **API (Antigravity):** `/new-slice Implement docs/specs/<name>.md. Change nothing outside it.`
- **UI (Antigravity):** `/ui-feature Implement docs/specs/<name>.md with npm run dev:mock. Change nothing in API/.`
- **Small task (Gemma):** `tools/gemma.py docs/tasks/<name>.md`
- **Review (Claude):** `/review-slice <name>`

## Hooks
All logic is in `.agents/hooks/agent_hook.py`.

| Check | Claude | Antigravity | Cline CLI | git |
| :--- | :-: | :-: | :-: | :-: |
| Block destructive commands and secrets | yes | yes | yes | no |
| Ask before a push | yes | yes | yes | no |
| Ask before a commit | no, it leads | yes | yes | no |
| Format edited C#, TypeScript and CSS | yes | yes | yes | no |
| Build, lint and test before finishing | yes | yes | `gemma.py` does it | at commit |
| Refuse data files in a commit | no | no | no | yes |

These are guard rails, not security. Antigravity ignores a hook that crashes. Cline skips hooks in yolo mode, the default for `cline "prompt"`; `gemma.py` uses `--act`, which keeps them on.

## What needs the owner
- Pushing, because the repo is public.
- Checking rule values that the local files do not cover.
- Accounts, keys, spending or a system password.
