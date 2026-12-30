# Who does what

Claude Code leads: it plans, hands out, reviews and commits. It does not build what Gemma or Antigravity can build (the owner's rule, 2026-12-30). The owner is asked only for the items at the end of this page.

| Agent | Give it | Keep away from | Measured, 2026-12-30 |
| :--- | :--- | :--- | :--- |
| Claude Code | Specs, schema, hard queries, changes across repos, review, commits | Boilerplate others can do | |
| Antigravity, or Claude Sonnet | Heavy work from a written spec: a slice, a feature, a bug fix | Changing the design | Fastest: under a minute for each judged task. Uses quota |
| Cline + `gemma4:12b` | The easiest: one file with an exact recipe | Anything that needs two files or a decision | Slower, 1 to 4 minutes on a free Mac. Costs nothing |

Live numbers: `tools/usage.py report`. There are too few runs yet to rank them.

## Roles
A role is a short description of how to do one kind of job. The files in `.agents/roles/` work in two places: a task names one with `role:`, and Claude Code reads the same files as subagents (`.claude/agents`).

| Role | Job | Usually done by |
| :--- | :--- | :--- |
| `implementer` | Build from a spec, more than one file | Antigravity |
| `tester` | Tests that fail when the code breaks | Gemma for one file, Antigravity for more |
| `documenter` | Keep docs true and short | Gemma |
| `translator` | English and Spanish texts | Gemma or Antigravity |
| `reviewer` | Find faults, change nothing | Claude Code only |

A new role needs a job that comes back often and that no role covers.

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
  review -->|clean| commit[Local commit in that repo, hooks check again]
  commit --> push{{Owner approves the push}}
  push --> pr[Pull request, auto-merge on] --> gate[Pipeline, Copilot, conversations] --> main[main]
```

The gate is drawn in [architecture.md](architecture.md). Claude Code answers Copilot: it fixes high and medium findings, replies to each one, and only then resolves the conversation.

## Two agents at once
Agents may share the folder, but never a file. `tools/claims.py` keeps track and the hooks enforce it.

```mermaid
flowchart TB
  edit[Agent wants to change a file] --> free{Claimed by<br/>another agent?}
  free -->|yes| refuse[Refused: who has it, since when]
  free -->|no| same{Changed since this<br/>agent's last edit?}
  same -->|yes| reread[Refused once: read it again]
  same -->|no| claim[File is claimed, change goes ahead]
  claim --> done[Agent finishes and its checks pass] --> release[Claims are freed]
  claim --> silent[No sign of life for 30 minutes] --> release
```

| Situation | What happens |
| :--- | :--- |
| Two agents edit one file | The second is refused and told who has it |
| A shell command names a claimed file and would change it | Refused |
| `git stash`, `checkout`, `restore`, `reset`, `merge`, `pull` while another agent is working | Refused: they change everybody's files |
| Someone, you included, changes a file an agent is working on | The agent must read it again before its next change |
| A commit contains a file another agent is changing | Refused |
| `run_task.py` gets a task whose files are in use | It does not start |
| A scripted task edits outside its `edit` list | Refused. What still slips through is undone, except another agent's files |
| An agent crashes | Its claims end after 30 minutes, or at once with `tools/claims.py release <file>` |

`tools/claims.py` lists who is changing what. For large parallel work still give each agent its own `git worktree`: claims stop two agents from overwriting a file, not from making changes that do not fit together. The build and tests at each commit catch those.

Limits: any script that is started with the name of a claimed file is refused, even if it only reads it. A script that changes files without naming them is only noticed afterwards. Subagents of one Claude session count as one owner. Cline ends its run when a step is refused; `run_task.py` then starts a new session.

Tried for real on 2026-12-30: with a file held by Claude Code, Antigravity and Cline were each asked to change it. Both were refused and the file stayed as it was.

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
| Refuse a file another agent is changing | yes | yes | yes | yes |
| Refuse data files in a commit | no | no | no | yes |
| Log tokens at the end | yes | yes | `run_task.py` does it | no |

These are guard rails, not security. Antigravity ignores a hook that crashes. Cline skips hooks in yolo mode, the default for `cline "prompt"`; `run_task.py` uses `--act`, which keeps them on.

## What needs the owner
- Pushing, because the repo is public.
- Checking rule values that the local files do not cover.
- Giving an app access to a repo, accounts, keys, spending or a system password.
