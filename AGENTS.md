# warhammer-coach

Trains a new player for Warhammer 40,000 (11th edition), starting with 1000-point games. `API/` is .NET, `UI/` is React, `extractor/` is Python and turns the owner's rulebooks into local text.

Shared rulebook for Claude Code, Antigravity and Cline. Keep it short; detail lives in skills and `docs/`.

## Always
- The repo is public. Never add rules text, datasheets, photos, PDFs or Games Workshop art. Game text stays in `~/Downloads/40k-core-rules-text`.
- For rules questions use the `wh40k-rules` skill. Never answer from memory: editions differ.
- Answers shown to the player are computed or checked in code, never decided by a language model.
- Never push without the owner's yes. Claude Code may commit locally on a feature branch; other agents ask first.
- Every pull request gets auto-merge turned on when it is opened (`gh pr merge <n> --auto --merge`). It merges only when the required checks and reviews pass.
- Spend few tokens: read only what the task needs, load one skill, and search the web only when the repo has no answer.
- "Collision" means another agent has that file or changed it. Never work around it: read the file again, take other work, or tell the user.
- Do only the task asked. If it needs a design decision not covered here, stop and ask.

## Code
- At most 3 parameters per function or constructor; group the rest. Simple and readable beats clever. No abstraction without a second use.
- **API:** .NET 10, Minimal APIs, vertical slices, FluentValidation, EF Core 10 on PostgreSQL, xUnit v3, Aspire 17. One small repository per area. No MediatR, AutoMapper or generic repository. No auth until phase 2.
- **UI:** React 19, TypeScript, Vite, Tailwind 4, TanStack Router, Query and Form, Zod, Axios, Motion. Redux Toolkit only for a running game, Zustand only for device preferences. Storybook, Vitest, MSW, Playwright.
- Colour never carries meaning alone, and never red against green.

## Commands
| Do | Run |
| :--- | :--- |
| Start or stop everything | `tools/stack.sh up`, `tools/stack.sh down` |
| Check the API (in `API/`) | `dotnet build`, `dotnet test --project tests/Api.UnitTests` |
| Check the UI (in `UI/`) | `npm run check`, `npm test` |
| UI without the API (in `UI/`) | `npm run dev:mock`, `npm run storybook` |
| After an API contract change (in `UI/`) | `npm run api:types` |
| End to end | `tools/stack.sh e2e` |
| Hand a task to the cheapest model | `tools/run_task.py docs/tasks/<name>.md` |
| Who is changing what | `tools/claims.py` |
| Token report | `tools/usage.py report` |

## Skills: read the matching one first
- API: `new-slice`, `ef-query`, `write-tests`
- UI: `ui-design`, `ui-component`, `ui-feature`, `ui-form`, `ui-tests`
- Both: `training-card`, `review-slice`, `wh40k-rules`

## Done means
The checks above pass with no warnings. Say what you ran, and what failed or was skipped.
