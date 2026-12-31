# General Agentic Workflow

This document consolidates the agentic orchestration diagram and workflow patterns for the warhammer-coach project.

## Overview

- **Leader**: Claude Code (Opus) - contracts, design, reviews, commits
- **Builders**: Antigravity (Gemini), Codex (ChatGPT Plus), Local model (level 1)
- **Guard rails**: Hooks enforce safety; owner approves pushes (public repo)

---

## Agent Roles & Responsibilities

| Agent | Give it | Not this | Limits |
| :--- | :--- | :--- | :--- |
| **Claude Code (Opus)** | Contracts, design, schema, rules of the game, changes across repos, reviews, git, task splitting | What others can build | None by script, hands out first |
| **Antigravity (Gemini)** | UI features, slices, design pages, texts | Design decisions | 300K tokens, 15 minutes; asks before commit |
| **Codex (ChatGPT Plus)** | API slices with failing tests, texts | Drawings and layout | 300K tokens, 15 minutes; tokens only known at end |
| **Local model (level 1)** | To be decided by benchmark | — | Being re-chosen |

### Role Descriptions

| Role | Give it | Not this | Agent |
| :--- | :--- | :--- | :--- |
| `implementer` | Build from a spec, more than one file | One file only | Antigravity or Codex |
| `tester` | Tests that fail when the code breaks | One file only | Local model (to be decided) for one file; others for more |
| `documenter` | Keep docs true and short | Code changes | Antigravity; local model (to be decided) for one new page |
| `translator` | English and Spanish texts | Code changes | Antigravity or Codex |
| `reviewer` | Find faults, change nothing | Committing | Claude Code only |
| `rules-checker` | Compare taught content with rulebook | Code changes | Claude Code only |

### Notes on Special Roles

- **planner**: Claude Code with `write-task` (not a separate role)
- **designer**: `ui-design` holds design rules (not a separate role)
- **release manager**: `answer-review` handles pull requests (not a separate role)

---

## Main Orchestration Flow

In the diagrams and tables below, "Gemma" is the level 1 model that `tools/run_task.py` runs today.

```mermaid
flowchart TB
  idea[Next item in roadmap.md] --> spec[Claude writes docs/specs/name.md]
  spec --> size{run_task.py:<br/>how big?}
  size -->|one file, no decisions| gemma[Gemma]
  size -->|one slice or feature| agy[Level 2]
  size -->|crosses parts, or new design| claude[Claude Code]
  gemma -->|checks fail, tries remain| agy
  gemma -->|no tries remain or interrupted| claude
  agy -->|checks fail, other available and tries remain| other[The other tool] -->|checks fail| claude
  agy -->|no other, or stopped early| claude
  other --> review
  agy --> review[Claude: review-slice]
  gemma --> review
  claude --> review
  review -->|findings| fix[Author fixes] --> review
  review -->|clean| commit[Local commit in that repo, hooks check again]
  commit --> push{{Owner approves the push}}
  push --> pr[Pull request, auto-merge on] --> gate[Pipeline, Claude review, conversations] --> main[main]
```

### Flow Explanation

1. **Spec phase**: Claude writes documentation/specs from roadmap items
2. **Routing**: Task size determines which agent handles it
3. **Escalation path**: Failures trigger escalation to larger agents
4. **Review**: Always reviewed by `review-slice` before local commit
5. **Gate**: Pipeline checks, Claude review, and conversation resolution required for merge

---

## File Claims & Collision Handling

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

### Claim Rules Summary

| Situation | What happens |
| :--- | :--- |
| Two agents edit one file | The second is refused and told who has it |
| A recognized shell write command names a claimed file | Refused |
| Claude Code changes files with a script while tasks run | It claims them first: `tools/claims.py take <file>` |
| Unclaimed changes made during a session in the same repo | May be undone, with a copy in `.gemma/strays` |
| New files and commits | Always stay |
| Git commands in a repo where another agent is working (`stash`, `switch`, `checkout`, etc.) | Refused when they can change files there |
| Someone changes a file an agent is working on | The agent must read it again before its next change |
| A commit contains a file another agent is changing | Refused |
| `run_task.py` gets a task whose files are in use | It does not start |
| A scripted task edits outside its `edit` list | Refused; what slips through is undone |
| An agent crashes | Its claims end after 30 minutes, or at once with `tools/claims.py release <file>` |

### Parallel Work Strategy

Use **a copy per task** (`tools/run_tasks.py --copies`) for parallel work in one repo. Claims prevent overwrites, not misalignment—the build and tests catch inconsistencies.

---

## Three-Try Escalation System

| Level | Agent(s) | Use For | Escalation |
| :--- | :--- | :--- | :--- |
| **Level 1** | Gemma | Small, single-file tasks | Max 2 tries → Level 2 |
| **Level 2** | Antigravity/Codex | Slices or features | Can escalate to other tool or Claude |
| **Level 3** | Claude Code | Cross-repo work, new designs, contracts, reviews | Final authority |

---

## Available Commands

| Command | Purpose |
| :--- | :--- |
| `/write-task` | Split into tasks for parallel execution |
| `/answer-review` | Handle pull requests with auto-merge |
| `/review-slice <name>` | Review a finished change |
| `tools/answer.sh <repo> <pr> <comment> "<text>"` | Answer and resolve a finding |
| `tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md` | Execute multiple tasks in parallel |

### Prompt Examples

- **Spec (Claude)**: `Write docs/specs/<name>.md for <feature>. No code.`
- **Any work**: `/write-task`, then `tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md`
- **Pull requests**: `/answer-review`
- **Taught texts (Claude)**: `Use the rules-checker on <file>`
- **By hand in Antigravity**: `/new-slice Implement docs/specs/<name>.md. Change nothing outside it.`

---

## Hooks

All logic resides in `.agents/hooks/agent_hook.py`.

| Check | Claude | Antigravity | Codex | Cline CLI | git |
| :--- | :-: | :-: | :--- | :--- | :-: |
| Block destructive commands and secrets | yes | yes | yes | yes | no |
| Ask before a push | yes | yes | refuses | yes | no |
| Ask before a commit | no, it leads | yes | refuses | yes | no |
| Format edited C#, TypeScript and CSS | yes | yes | yes | yes | no |
| Build, lint and test before finishing | yes | yes | by hand: yes. Tasks: `run_task.py` | `run_task.py` does it | at commit |
| Refuse a file another agent is changing | yes | yes | yes | yes | yes |
| Refuse data files in a commit | no | no | no | no | yes |
| Log tokens at the end | yes | yes | `run_task.py` does it | `run_task.py` does it | no |

### Guard Details

The guard refuses:
- Force push, hard reset, force clean/add, commits with `--no-verify`, recursive force delete
- Docker data deletion, database drop
- Secret files in commands or paths
- Generated migration file paths

**Important**: These are guard rails, not security. Antigravity ignores a crashing hook; Cline skips hooks in yolo mode (default for `cline "prompt"`); `run_task.py` uses `--act` which keeps them enabled.

---

## What Needs Owner Approval

The owner must approve:
1. **Pushes** - because the repo is public
2. **Rule values** - checking that local files don't cover all cases
3. **Access grants** - giving an app access to a repo, accounts, keys, spending, or system passwords

---

## Related Documentation

- `docs/automation.md` - Automation flow diagrams
- `docs/token-control.md` - Token limits and escalation
- `docs/architecture.md` - Backend architecture diagrams
- `docs/frontend-design.md` - Frontend design flows
- `.agents/skills/write-task/SKILL.md` - Task splitting workflow description
