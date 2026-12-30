---
name: new-slice
description: Add an API endpoint as a vertical slice with validator, repository method and tests. Use for any new or changed endpoint.
---

# New slice

Patterns in `API/src/Api/Features/`: `Players/SavePlayer.cs` (simple), `Training/AnswerCard.cs` (with logic).

1. Create `<Area>/<UseCase>.cs`: a static class with `Request`, `Response`, `Validator`, `Map` and `Handle`.
2. `Handle` takes at most 3 parameters: `(request, repository, ct)`. If it needs more than one service, add a nested `Handler` class that gets them in its constructor, and use `(request, handler, ct)`.
3. Use `[AsParameters]` for query and route values. Handlers and repositories return `Result<T>`; `Handle` ends in `.ToHttp()`. A missing thing is `Error.NotFound(code, message)`. Never throw, never return null for "not found".
4. Add `ValidationFilter<Request>`, `.ProducesValidationProblem()`, `.ProducesProblem(404)` where it can happen, `.WithName("useCase")` and `.WithTags("Area")`.
5. Add only the repository method this slice needs; follow `ef-query`.
6. Register services and call `Map` in `Program.cs`.
7. Every message and text: `T("English", "español")`, words from `docs/spanish.md`.
8. Test with `write-tests`. Building updates `API/openapi/Api.json`: then run `npm run api:types` in `UI/`.

No mediator, mapper or base class.
