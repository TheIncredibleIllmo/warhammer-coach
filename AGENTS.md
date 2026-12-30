# warhammer-coach

Local Warhammer 40,000 (11th edition) coach. `extractor/` is Python (done). `API/` is the .NET back end (phase 1). `UI/` is not started.

This file is the shared rulebook for Claude Code, Antigravity and Cline. Keep it short; put detail in skills.

## Always
- The repo is public. Never add rules text, datasheets, photos or PDFs. They live in `~/Downloads/40k-core-rules-text`.
- For rules or datasheet questions, use the `wh40k-rules` skill. Never answer from memory.
- Never push without the owner's yes. Claude Code may commit locally on a feature branch; other agents ask first.
- Do only the task asked. If it needs a design decision not covered here, stop and ask.

## Back end stack
.NET 10, C#, PostgreSQL, EF Core 10, Minimal APIs, FluentValidation, xUnit v3, Aspire 17 (local Docker). No MediatR, no AutoMapper, no generic repository. Auth is phase 2: do not add it.

## Code rules
- Vertical slices: `API/src/Api/Features/<Area>/<UseCase>.cs` holds request, response, validator, endpoint and handler.
- At most 3 parameters per method or constructor, `CancellationToken` included. Group the rest in a record. Records are exempt. A test enforces this.
- One repository interface per area, only with the methods its slices use. It returns DTOs for reads.
- Read queries: `AsNoTracking`, project with `Select`, paginate with a stable order, no lazy loading, no N+1.
- Async all the way and pass `CancellationToken`.
- Simple and readable beats clever. No abstraction without a second use.

## Commands (run inside `API/`)
- Build: `dotnet build`
- Unit tests: `dotnet test --project tests/Api.UnitTests`
- Run locally (needs Docker Desktop running): `dotnet run --project src/AppHost`

## Skills
`scaffold-backend`, `new-slice`, `ef-query`, `write-tests`, `review-slice`, `wh40k-rules`. Read the matching one before starting.

## Done means
Build has no warnings and unit tests pass. Report what you ran and what failed or was skipped.
