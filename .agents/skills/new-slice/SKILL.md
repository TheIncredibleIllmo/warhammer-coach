---
name: new-slice
description: Add an API endpoint as a vertical slice with validator, repository method and tests. Use for any new or changed endpoint.
---

# New slice

Pattern: `API/src/Api/Features/Units/ListUnits.cs` and `UnitRepository.cs`.

1. Create `Features/<Area>/<UseCase>.cs`: a static class with `Request`, `Response`, `Validator`, `Map`, `Handle`.
2. `Handle` takes at most `(request, repository, ct)`. Use `[AsParameters]` for query or route values.
3. Return `TypedResults` (`Ok`, `Created`, `NotFound`, `ValidationProblem`).
4. Add `ValidationFilter<Request>` to the endpoint. Validator rules mirror database limits.
5. Add only the repository method this slice needs; follow `ef-query`.
6. Register new repositories and call `Map` in `Program.cs`.
7. Add tests with `write-tests`. Build and test.

Do not add services, mappers or base classes between the handler and the repository.
