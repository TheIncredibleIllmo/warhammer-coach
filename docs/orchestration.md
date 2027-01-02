# Who does what

Claude Code leads: it splits, writes contracts, reviews and commits. The others build. Codex replaces Copilot (the owner, 2026-12-30): see [the change](#from-copilot-to-codex). Nobody waits: every repo is a lane, and every lane has work (the owner's rules, 2026-12-30). The owner is asked only for the items at the end of this page.

| Agent | Give it | Not this | Limits |
| :--- | :--- | :--- | :--- |
| Claude Code (Opus) | Contracts, design, schema, rules of the game, changes across repos, reviews, git, and tasks the runner stops | What others can build | None by script, so it hands out first |
| Antigravity (Gemini) | UI: new screens, layout, drawings, visual polish (on trial), design pages, texts. The left hand | Design decisions | 300K tokens, 15 minutes. Asks before a commit |
| Codex (ChatGPT Plus) | Backend: API slices with failing tests, database, tools, hard bugs, tests, texts. The right hand | | 300K tokens, 15 minutes. Tokens are only known when a run ends |
| Gemma 4 12B (local) | One new file from an exact recipe, or up to three edits | Many small edits in one long page: eight of them cost 306K tokens. New files full of quotation marks | One at a time (owner's rule), 32K window, 4 sessions of 10 minutes. Stopped after 5,000 pieces of one answer: it can loop |
| Qwen 3.5 9B (local, on the gaming PC) | The same as Gemma, at the same time | Until 10 runs are judged: only tasks with an exact recipe | As Gemma. Only when `.gemma/local.json` names the PC and it answers |
| Claude Sonnet | Stand-in for level 2 when neither of the two is installed, or when chosen | | As Antigravity |

These strengths are preferences, not walls: when one is out of quota or has nothing to do, it takes the other's work, and the runner still picks. Measured on 2027-01-01: on API tasks Codex passed 15 of 16 (14 first try) and Antigravity 9 of 12 (7). On UI code Codex passed 15 of 15 and Antigravity 18 of 20, about twice as fast. Nothing measures looks or images yet, so Antigravity's design strength is not proven.

`tools/usage.py report`, 2026-12-30:

| Tool | Runs | Pass rate | Tokens per passed task, with cached | Average time |
| :--- | ---: | ---: | ---: | ---: |
| Antigravity | 46 | 95% | 289,513 | 67 s |
| Copilot (removed) | 24 | 89% | 280,442 | 87 s |
| Claude Opus as a subprocess | 6 | 50% | 345,543 | 38 s |
| Gemma | 19 | 100% | 70,281 | 221 s |

Fewer than 10 runs are too few to decide on, and each tool got different work. See [routing](token-control.md#levels-and-limits) for how the runner chooses.

## Local model
Tested on the Mac on 2026-12-31, 12 runs each, four small Python tasks:

| Setup | Passed | Note |
| :--- | ---: | :--- |
| Ollama, `gemma4:12b` | 12 | **Chosen.** Five broken editor calls, all retried |
| llama.cpp, Gemma 4 12B | 10 | No broken tool calls |
| llama.cpp, Qwen3-Coder 30B (3-bit) | 10 | Fast, but left a one-line bug or changed more than asked, and wrote outside its copy |

Qwen3-Coder on Ollama was not run: with our model file, 1 of 10 first tool calls was read as one.

The gaming PC (RTX 3060, 12 GB) was tested on its own, on Ollama 0.40.26:

| Model | Used for | Result there |
| :--- | :--- | :--- |
| `qwen3.5:9b` | OpenCode, interactive work | 13 of 13 tool calls, `edge-test` passed, 6.2 GB of video memory |
| `gemma4:12b` | Level 1 runner tasks | 13 of 13 tool calls. Needs a large output limit (12288), about 10 GB |

Single canary runs, so fewer than 10. The Mac reaches the PC's Ollama over Tailscale (checked 2026-12-31), but the runner is not set up to use it. Details: [local-model-eval.md](local-model-eval.md).

## Three tries
A task gets at most three tries. A local model gets at most two; if its checks still fail and a try remains, level 2 gets the rest. At level 2, if another Antigravity or Codex is installed, the first tool gets at most two tries and the other gets the rest; otherwise the first can use all three. Level 3 stays with Opus. Interruption, or a level 2 or 3 run that hits its budget or writes nothing, stops early. Claude Code takes over from `.gemma/<name>.handoff.md`. A task is never handed out a fourth time.

## Lanes
```mermaid
flowchart LR
  contract[Claude: contract,<br/>failing tests, texts] --> api[API lane] & ui[UI lane] & docs[Shared lane]
  api --> review[Claude: review,<br/>real files, look at the page]
  ui --> review
  docs --> review
  review --> e2e[e2e lane]
```
**Nobody idles** (the owner's rule). Each agent has a running task and a ready one behind it. While Claude Code writes a contract, the others work through a stock of tasks that need none: missing tests, stories, drawings, docs. Whoever finishes gets the next task before anything else is done.

| When | Claude Code does |
| :--- | :--- |
| A session starts | `tools/run_tasks.py` shows the free repos. Hand out the stock first, then plan |
| A task ends | Start the next one in that repo, then review |
| Two agents are free but only one repo is | Give each its own copy of the project, see below |
| No task is ready | Look in this order: open findings, missing tests, pages without a story, docs that are behind, the roadmap |

`tools/run_tasks.py` runs different repos side by side and one repo in order, because two agents would break each other's build. A task spanning repos joins their lanes. When a task fails, later tasks in its lane do not start. Locks in `run_task.py` also hold when tasks are started separately.

## A copy per task
`tools/run_tasks.py --copies <one>.md <two>.md` makes the copies itself and runs two tasks at once; then review, commit, merge and remove by hand, as in steps 3 and 4. Small tasks for different repos run in the project folder. Everything that takes longer, changes `tools/`, or shares a repo with other work gets its own copy:

1. `tools/workspace.py add <topic> --agent <owner> --from claude/<batch>` makes git worktrees of all five repos next to the project, on branches `<owner>/<topic>`. It takes seconds.
2. Start the task in there: `cd ../warhammer-coach-work/<topic> && tools/run_task.py docs/tasks/<topic>.md`. Commit the task file first: a copy only holds what is committed.
3. Review and commit in the copy, then join the branch from the project folder: `git merge <owner>/<topic>`.
4. `tools/workspace.py remove <topic>`. It refuses while something in there is saved nowhere else.

All copies share one ledger, one list of agents without quota, one lane for Gemma and one for Qwen. Up to four copies work at once: one for each builder. A task without a chosen tool goes to whoever is idle. Claims and the other lanes belong to each copy, so two agents never wait for each other's files. Tried for real on 2026-12-30: two Antigravity tasks in the same repo at the same time, joined without a conflict.

## Drift and canaries
- `tools/usage.py drift` compares the last 10 runs of each agent with everything before. An alarm means a first-try rate under 60%, or tokens per passed task more than doubled. Look at it before you split a job.
- After an alarm, and after a change of model, tool or rules: `tools/canaries.py run --tool <agent>`, five [frozen tasks](canaries/README.md). The agent gets no other work until they pass.
- Canaries pass but the alarm stays: the tasks are the problem. Make them smaller, name the exact patterns to copy, and look at what failed in the first tries.
- Canaries fail too: the agent got worse. Undo the last change of rules or model, or route around it.

Measured on 2026-12-30, after the new checks, branch rule and copies were in:

| What | Result |
| :--- | :--- |
| Alarm | Antigravity passed 40% of its last 10 tasks on the first try, 72% before |
| Its canaries | 5 of 5 on the first try, 82K to 173K tokens with cached ones |
| Reading | The agent is fine, the newest tasks were not: tools with four or five requirements each |
| Gemma's canary | `edge-test` failed after 3 tries and 25 minutes. Ollama could not parse four of its edits: the test is about quotation marks. Its other tasks passed, so it only gets tasks with few quotes |
| Length of a task | First try 18 of 25 under 300 words, 7 of 12 above. A hint, not a proof |

There is no canary run from before these changes, so they are not proven to help. That shows in `drift` after the next 10 tasks of each agent. Until then: one requirement group per task, under 300 words, and a second task instead of a longer one.

## From Copilot to Codex
| Step | State |
| :--- | :--- |
| Codex CLI installed, signed in with ChatGPT, connected to GitHub | Done |
| Documents | Done |
| Runner: `tools/run_task.py` hands tasks to Codex, counts tokens, notices a used-up quota | Built. The quota message is a guess until one is seen |
| Guard: `.codex/` and `agent_hook.py`, tried for real: a claimed file and a commit were refused | Done |
| Baseline: `tools/canaries.py run --tool codex` | Done 2026-12-30: 5 of 5, each on the first try in its latest run. 65K to 344K tokens with cached ones |
| Review: Claude reviews every pull request (the owner, 2026-12-30), in `pull-request.yml` of all five repos | Done: each repo has the secret `CLAUDE_CODE_OAUTH_TOKEN` |

Codex does not support a hook that asks: it runs the command anyway. So its guard refuses a commit or a push.
The reviews use the usage limits of the owner's Claude plan. Out of usage, the check fails: run it again later.
A fork or Dependabot pull request fails the check, because it gets no secret.
A pull request can change its own copy of the check, so read a change to `pull-request.yml` yourself.

## When a tool is out of quota
Nobody buys more.

| Gap | Instead |
| :--- | :--- |
| A second builder | `run_tasks.py --copies`: two tasks of the other one at once, and Gemma beside them |
| A second opinion after a miss | The other builder gets all three tries, then Claude Code takes over |
| The review a pull request needs | Claude Code reviews and commits on the branch. The pull request waits. The rule is lifted only when the owner says so, for that batch |
| Both builders are out | Gemma and Qwen for one-file tasks, Claude Code for the rest |

## When something stops halfway
A closed session, a sleeping Mac or a crashed agent leaves work behind. Run `tools/recover.py` in the project folder before you start anything new: it shows everything below and changes nothing.

| Look | With | Then |
| :--- | :--- | :--- |
| Files still claimed | `tools/claims.py` | They free after 30 minutes. `release <file>` only when that agent is gone |
| A repo still busy | `tools/run_tasks.py` | A lane frees itself when its process ends |
| Copies left over | `tools/workspace.py list` | Review and merge, then `remove` |
| Unfinished task | `.gemma/<name>.handoff.md` | Claude Code finishes it, or voids it. It is not handed out a fourth time |
| Changed files | `git -C <repo> status` | Read them before you keep or drop them |
| A program still running | your own task ids | Stop only what you started |

## Lessons
A collision, a wrong check, weak work or a wrong report adds one line to `MEMORY.md` the same day.
At the end of a feature Claude Code reads it through: a line that a tool now enforces is deleted, a line that
happened twice becomes a task for a tool. `tools/usage.py drift` says whether it helped. A task that writes a test gets the section "Writing tests" in its prompt, whoever does it.

## Fresh sessions
Long sessions forget and cost more: the longest one so far had 26 summaries. Claude Code works on one feature per session and hands over in `CONTINUE.md`, which git ignores. A hook shows it when a session starts, and `tools/run_task.py` keeps the last eight results in it, so they survive a session that is cut off. After the second summary it finishes its task and stops. The other agents always start fresh: their hand-over is the note that `tools/run_task.py` writes.

## Roles
A role is a short description of how to do one kind of job. The files in `.agents/roles/` work in three places: a task names one with `role:`, and Claude Code reads the same files as subagents (`.claude/agents` is a link to that folder). Codex gets the role through its task; `.codex/agents` holds seven of them, not the four that are Claude Code only.

| Role | Job | Usually done by |
| :--- | :--- | :--- |
| `implementer` | Build from a spec, more than one file | Antigravity or Codex |
| `tester` | Tests that fail when the code breaks | Gemma for one file, others for more |
| `documenter` | Keeps the README, docs and skills true after a change, and documents the agentic and app workflows. Short, with links | Antigravity. Gemma for one new page |
| `translator` | English and Spanish texts | Antigravity or Codex |
| `reviewer` | Find faults, change nothing | Claude Code only |
| `rules-checker` | Compare what we teach with the rulebook, change nothing | Claude Code only |
| `play-tester` | Look at the screens as a first-time player, change nothing | Claude Code only |
| `teacher` | Judge whether a feature makes the game easier to learn, change nothing | Claude Code only |
| `acceptance` | Check a finished feature against the product owner's promises, change nothing | Claude Code only |
| `ux-validator` | Judge whether a screen is friendly and easy to understand, change nothing | Claude Code only |
| `obsidian-keeper` | Keep the owner's private notes in the `Warhammer Coach` folder of Obsidian true, change no other folder | Claude Code only |

The **product owner** is the orchestrator, not a role of its own: two deciders would only disagree. It writes each decision with its promises ("Done when") in `docs/decisions/<feature>.md` before anybody builds. `teacher` reads that decision before it is built and the screen afterwards. `acceptance` checks the promises at the end. Both only read.

A new role needs a job that comes back often and that no role covers. Looked at and left out: planner (that is Claude Code with `write-task`), designer (`ui-design` holds the rules), release manager (`answer-review`).

`tools/run_task.py` picks the agent for one task, sets its budget and logs the tokens. See [token-control.md](token-control.md).

## Flow
```mermaid
flowchart TB
  idea[Next item in roadmap.md] --> spec[Owner decision in docs/decisions/name.md,<br/>tasks in docs/tasks]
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
  main --> done[End of every feature] --> documenter[documenter: docs of the repos]
  done --> obsidian[obsidian-keeper: the owner's notes]
  documenter & obsidian --> continue[Claude: CONTINUE.md]
```

At the end of every feature, once its change is on `main`, two roles run: `documenter` makes the README, docs and skills true, and `obsidian-keeper` makes the notes in Obsidian true. Claude Code then writes `CONTINUE.md`.

The gate is drawn in [architecture.md](architecture.md). Claude Code fixes high and medium findings, then uses `tools/answer.sh <repo> <pr> <comment> "<text>"` to reply and resolve. Use the first comment's ID in the conversation.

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
| A recognized shell write command names a claimed file | Refused |
| Claude Code changes files with a script while tasks run | It claims them first: `tools/claims.py take <file>`. Unclaimed changes made during a session in the same repo may be undone, with a copy in `.gemma/strays`. New files and commits always stay |
| `git stash`, `switch`, `checkout`, `restore`, `reset`, `merge`, `rebase`, `pull` in a repo where another agent is working | Refused when the command can change files there. If the repo cannot be determined, all other claims block it |
| Someone, you included, changes a file an agent is working on | The agent must read it again before its next change |
| A commit contains a file another agent is changing | Refused |
| `run_task.py` gets a task whose files are in use | It does not start |
| A scripted task edits outside its `edit` list | Refused. What still slips through is undone, except another agent's files |
| A scripted task writes outside its project folder, also into the real project from a copy | Refused by the file tools. Shell commands can still do it |
| An agent crashes | Its claims end after 30 minutes, or at once with `tools/claims.py release <file>` |

`tools/claims.py` lists who is changing what. For parallel work in one repo use [a copy per task](#a-copy-per-task): claims stop two agents from overwriting a file, not from making changes that do not fit together. The build and tests at each commit catch those.

Limits: a recognized script command naming a claimed file is refused, even if it only reads it. A script that changes files without naming them is only noticed afterwards. Subagents of one Claude session count as one owner. Without a session ID, both hooks use `<agent>:` as owner, and `claims.py take` uses `shell:<parent pid>`. All use `COACH_OWNER` when it is set. Cline ends its run when a step is refused; `run_task.py` can start another session.

Tried for real on 2026-12-30: with a file held by Claude Code, Antigravity and Cline were each asked to change it. Both were refused and the file stayed as it was.

## Prompts
Skills are the slash commands in all tools.

- **Decision (owner, with Claude):** `Write docs/decisions/<name>.md for <feature>, one "Done when" per promise. No code.`
- **Any work:** `/write-task`, then `tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md`
- **Pull requests:** `/answer-review`
- **Taught texts (Claude):** `Use the rules-checker on <file>`
- **By hand in Antigravity:** `/new-slice Implement docs/tasks/<name>.md. Change nothing outside it.`
- **Review (Claude):** `/review-slice <name>`

## Hooks
All logic is in `.agents/hooks/agent_hook.py`.

| Check | Claude | Antigravity | Codex | Cline CLI | git |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Block destructive commands and secrets | yes | yes | yes | yes | no |
| Ask before a push | yes | yes | refuses | yes | no |
| Ask before a commit | no, it leads | yes | refuses | yes | no |
| Format edited C#, TypeScript and CSS | yes | yes | yes | yes | no |
| Build, lint and test before finishing | yes | yes | by hand: yes. Tasks: `run_task.py` | `run_task.py` does it | at commit |
| Refuse a file another agent is changing | yes | yes | yes | yes | yes |
| Refuse data files in a commit | no | no | no | no | yes |
| Log tokens at the end | yes | yes | `run_task.py` does it | `run_task.py` does it | no |

The guard refuses recognized force push, hard reset, force clean or add, commit with `--no-verify`, recursive force delete, Docker data deletion, database drop, secret files in commands or paths, and generated migration file paths. The commit hook also refuses staged data or secret files.

These are guard rails, not security. Antigravity ignores a hook that crashes. Cline skips hooks in yolo mode, the default for `cline "prompt"`; `run_task.py` uses `--act`, which keeps them on.

## What needs the owner
- Pushing, because the repo is public.
- Checking rule values that the local files do not cover.
- Giving an app access to a repo, accounts, keys, spending or a system password.
