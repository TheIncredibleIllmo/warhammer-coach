# Agentic workflow: overview

Claude Code splits, reviews and commits. Other agents build. The owner decides, pushes and merges.
This page is the map. Each detail lives on one page only; the links below lead there.

| To learn about | Read |
| :--- | :--- |
| Who builds what, the roles, lanes, copies, collisions, hooks, prompts | [orchestration.md](orchestration.md) |
| Levels, budgets, the usage ledger and its report | [token-control.md](token-control.md) |
| What runs by itself, what is next, the brakes | [automation.md](automation.md) |
| Repos, pipelines and the merge gate | [architecture.md](architecture.md) |
| How the app itself is built | [frontend-design.md](frontend-design.md), [backend-design.md](backend-design.md) |
| One feature, as an example of the whole flow | [guided-turn/README.md](guided-turn/README.md) |
| Rules for every agent | [AGENTS.md](../AGENTS.md) |

## Who does what

| Who | Gives it |
| :--- | :--- |
| Owner | Goals, decisions, pushes, merges, money, accounts |
| Claude Code (Opus) | Splitting work, contracts, failing tests, reviews, git, the notes at the end of a feature |
| Antigravity (Gemini) and Codex (ChatGPT) | Building: slices, screens, tests, texts |
| Gemma 4 12B (local) and Qwen 3.5 9B (local, gaming PC) | One-file tasks with an exact recipe |

Roles say how each kind of job is done. There are eleven, in `.agents/roles/`: see [the role table](orchestration.md#roles).

## The flow in short

```mermaid
flowchart LR
  goal[Owner: goal or decision] --> split[Claude: tasks and contracts]
  split --> build[Builders: Antigravity, Codex, Gemma, Qwen]
  build --> review[Claude: review]
  review -->|findings| build
  review --> commit[Local commit] --> pr[Pull request] --> main[main]
  main --> done[End of feature: documenter,<br/>obsidian-keeper, CONTINUE.md]
```

The full flow, with the escalation path, is in [orchestration.md#flow](orchestration.md#flow).

## Rules that hold everywhere
- Nothing is pushed without the owner's yes. All five repos are public.
- One file, one agent at a time: [claims](orchestration.md#two-agents-at-once).
- A task gets at most three tries, then Claude Code takes it over: [three tries](orchestration.md#three-tries).
- Every feature ends with the notes and docs steps in the flow above.
