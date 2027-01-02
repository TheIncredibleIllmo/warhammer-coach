# Towards automatic

The goal: the owner names a goal, and gets a merged, tested change with a report. This page says what runs by itself today, what comes next, and what never will.

```mermaid
flowchart LR
  goal([Owner: goal]) --> plan[Claude: spec and tasks]
  plan --> run[run_task.py:<br/>role, cheapest level, budget]
  run --> review[Claude: review]
  review -->|weak| reject[Record rejection]
  review --> pr[Pull request]
  pr --> gate[Pipeline and review bot]
  gate -->|findings| run
  gate -->|green| main[main]
  main --> report[Report and ledger]
  report -. numbers inform routing .-> plan
```

| Step | Today |
| :--- | :--- |
| Pick the model, watch the budget, up to three tries | automatic; see [limits](token-control.md#levels-and-limits) |
| Run the lanes side by side, stop a lane that fails | automatic, `tools/run_tasks.py` |
| Keep agents off each other's files | automatic, with [limits](orchestration.md#two-agents-at-once) |
| Checks at commit, pipeline, auto-merge | automatic |
| Split a goal into tasks, review, answer the reviewer | Claude Code, started by the owner. Skills `write-task` and `answer-review` |
| Docs and the owner's notes after a feature | Claude Code runs the roles `documenter` and `obsidian-keeper`; no script. See [the flow](orchestration.md#flow) |

## Next steps
1. **A copy for each task.** Works since 2026-12-30, started by hand ([how](orchestration.md#a-copy-per-task)). Next: the runner makes and removes it by itself.
2. **Findings become tasks.** A script turns the reviewer's open findings into task files. High and medium ones need a failing test first. Claude reviews the fix and answers.
3. **Pictures in the check.** Screenshots of changed stories next to the last good ones. On 2026-12-30 a drawing with dice over half the table passed every check.
4. **On a schedule.** Claude Code takes the next item of the roadmap, opens the pull request and writes the report.

Each step is worth it only when the one before has run ten times without help.

## Brakes
- A budget for each task (today), for each plan and for each day (to build).
- Two failed plans in a row stop everything until the owner looks.
- Nobody reviews their own work.
- The merge gate is never loosened to get something through.
- Known limit: a pull request brings its own copy of the review check (`pull-request.yml`). Today only the owner can merge, so that is fine. Before anybody else gets write access, or step 4 starts, move it to `pull_request_target`. GitHub blocks that on public repos until the owner allows it in the Actions policy.

## Stays with the owner
- Money, accounts and access.
- Rules of the game that no local source confirms.
- Step 4 pushes without asking each time. Today every push needs a yes, so that rule must be changed by the owner first.
