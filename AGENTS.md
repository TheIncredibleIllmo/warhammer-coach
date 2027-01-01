# warhammer-coach

Trains a new player for Warhammer 40,000 (11th edition), starting with 1000-point games. This shared repo holds the rules, skills, hooks, tools and docs. The code lives in four repos of its own, cloned into this folder by `tools/setup.sh`:

| Folder | Repo | What |
| :--- | :--- | :--- |
| `API/` | `warhammer-coach-api` | .NET back end |
| `UI/` | `warhammer-coach-ui` | React app |
| `e2e/` | `warhammer-coach-e2e` | Playwright tests on the real app |
| `extractor/` | `warhammer-coach-extractor` | Python, turns the owner's rulebooks into local text |

Commit in the repo you changed: `git -C API commit`.

Shared rulebook for Claude Code, Antigravity, Codex and Cline. Keep it short; detail lives in skills and `docs/`.

Codex starts in this folder. Before you change `API/`, `UI/`, `e2e/` or `extractor/`, read the `AGENTS.md` in it.

## Always
- All five repos are public. Never add rules text, datasheets, photos, PDFs or Games Workshop art. Game text lives only in the owner's private [library](docs/library.md): never in a repo, and no copy on a computer.
- For rules questions use the `wh40k-rules` skill. Never answer from memory: editions differ, and only the 11th counts.
- Answers shown to the player are computed or checked in code, never decided by a language model.
- Branches are `<owner>/<topic>`: `claude/`, `agy/`, `codex/`, `gemma/`. Start from the newest `origin/main`, never from a local `main` or a finished branch. Claude Code creates, joins and removes them; other agents stay on the branch they were given.
- Never push without the owner's yes. Claude Code may commit locally on a feature branch; other agents ask first.
- Spend few tokens: read only what the task needs, load one skill, and search the web only when the repo has no answer.
- Everything the player reads makes a hard game easy, guides them and is fun: follow `docs/wording.md`. It exists in English (USA) and Mexican Spanish (`docs/spanish.md`).
- Lessons learned: read `MEMORY.md` before you plan, review or write a test. Tell Claude Code about a new one.
- "Collision" means another agent has that file or changed it. Never work around it: read the file again, take other work, or tell the user.
- Do only the task asked. If it needs a design decision not covered here, stop and ask.

## Pull requests
- `main` only changes through a pull request. Auto-merge is on by default.
- It merges when the pipeline is green, Claude has reviewed the newest commit (the `review` check), and every conversation is resolved.
- Fix every high and medium finding before you resolve its conversation. Resolve one without a change only when it is wrong, and say why. Answer low ones too.
- A contract change: API first, then UI, then e2e.

## Code Review Rules
Report these as P1:
- Rules text, datasheets, photos, PDFs, Games Workshop art, secrets or personal data in a change: the repos are public.
- A wrong rule or number shown to the player, or one decided by a language model.
- Behaviour that changed without a test that would fail without it.
- A check, hook or merge gate made weaker.

## Code
- At most 3 parameters per function or constructor; group the rest. Simple and readable beats clever. No abstraction without a second use.
- **API:** handlers and repositories return `Result<T>`; expected problems are never exceptions. .NET 10, Minimal APIs, vertical slices, FluentValidation, EF Core 10 on PostgreSQL, xUnit v3, Aspire 17. One small repository per area. No MediatR, AutoMapper or generic repository. No auth until phase 2.
- **UI:** React 19, TypeScript, Vite, Tailwind 4, TanStack Router, Query and Form, Zod, Axios, Motion. Redux Toolkit only for a running game, Zustand only for device preferences. Storybook, Vitest, MSW, Playwright.
- Color never carries meaning alone, and never red against green.

## Commands
| Do | Run |
| :--- | :--- |
| Clone or update the four repos | `tools/setup.sh` |
| Read or change the rules library | `tools/rules.py list`, `cat <name>`, `put <file> <name>`, `check` |
| Start or stop everything | `tools/stack.sh up`, `tools/stack.sh down` |
| Show the whole app through a private dev tunnel | `tools/tunnel.sh up`, `tools/tunnel.sh down`, `tools/tunnel.sh status` |
| Check the API (in `API/`) | `dotnet build`, `dotnet test --project tests/Api.UnitTests` |
| Check the UI (in `UI/`) | `npm run check`, `npm test` |
| UI without the API (in `UI/`) | `npm run dev:mock`, `npm run storybook` |
| After an API contract change (in `UI/`) | `npm run api:types` |
| Check the extractor (in `extractor/`) | `python3 -m unittest discover tests` |
| End to end, both languages | `tools/stack.sh e2e` |
| Hand out tasks, side by side | `tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md` |
| Check the words the player reads | `tools/wording.py <file>` |
| Show open pull requests and findings | `python3 tools/prs.py` |
| Answer and resolve a finding | `tools/answer.sh <repo> <pr> <comment> "<text>"` |
| Who is changing what | `tools/claims.py` |
| What did a crash or a closed session leave behind? | `tools/recover.py` |
| Is every branch fit to work on? List finished ones | `tools/branches.py check`, `tools/branches.py clean` |
| Give a task its own copy of the project | `tools/workspace.py add <topic> --agent <owner>`, `list`, `remove <topic>` |
| Token report, and who got worse | `tools/usage.py report`, `tools/usage.py drift` |
| Test an agent with five frozen tasks | `tools/canaries.py run --tool <agent>` |

## Skills: read the matching one first
- API: `new-slice`, `ef-query`, `write-tests`
- UI: `ui-design`, `ui-component`, `ui-feature`, `ui-form`, `ui-tests`
- Both: `training-card`, `review-slice`, `wh40k-rules`
- Process: `write-task`, `answer-review`

## Done means
The checks above pass with no warnings. Say what you ran, and what failed or was skipped.
