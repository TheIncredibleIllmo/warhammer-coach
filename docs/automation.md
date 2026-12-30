# Towards automatic

The goal: the owner names a goal, and gets a merged, tested change with a report. This page says what runs by itself today, what comes next, and what never will.

```mermaid
flowchart LR
  goal([Owner: goal]) --> plan[Claude: spec and tasks]
  plan --> run[run_task.py:<br/>role, cheapest level, budget]
  run --> review[Claude: review]
  review -->|weak| run
  review --> pr[Pull request]
  pr --> gate[Pipeline and Copilot]
  gate -->|findings| run
  gate -->|green| main[main]
  main --> report[Report and ledger]
  report -. numbers decide who gets the next task .-> plan
```

| Step | Today |
| :--- | :--- |
| Pick the model, watch the budget, move up a level | automatic |
| Keep agents off each other's files | automatic |
| Checks at commit, pipeline, auto-merge | automatic |
| Split a goal into tasks, review, answer Copilot | Claude Code, started by the owner |

## Next steps
1. **Plans.** `docs/plans/<name>.md` lists tasks and what each waits for. One command runs them, side by side where the files differ, and stops at the first task that fails all its levels.
2. **A worktree for each task.** Then two agents cannot disturb each other at all, and a failed task is thrown away whole.
3. **Findings become tasks.** A script turns open Copilot findings into task files. High and medium ones need a failing test first. Claude reviews the fix and answers.
4. **On a schedule.** Claude Code takes the next item of the roadmap, opens the pull request and writes the report.

Each step is worth it only when the one before has run ten times without help.

## Brakes
- A budget for each task (today), for each plan and for each day (to build).
- Two failed plans in a row stop everything until the owner looks.
- Nobody reviews their own work.
- The merge gate is never loosened to get something through.
- Known limit: a pull request brings its own copy of the check that waits for Copilot (`pull-request.yml`). Today only the owner can merge, so that is fine. Before anybody else gets write access, or step 4 starts, move it to `pull_request_target`. GitHub blocks that on public repos until the owner allows it in the Actions policy.

## Stays with the owner
- Money, accounts and access.
- Rules of the game that no local source confirms.
- Step 4 pushes without asking each time. Today every push needs a yes, so that rule must be changed by the owner first.
