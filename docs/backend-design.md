# Back end design (phase 1)

## Layout
```
API/
  Coach.slnx  Directory.Build.props  global.json
  src/AppHost/              Aspire: PostgreSQL in Docker + Api
  src/Api/Features/<Area>/  one file per use case, plus the area's repository
  src/Api/Data/             DbContext, configurations, migrations
  src/Api/Common/           only what two or more slices use
  tests/Api.UnitTests/      validators, logic, architecture rules
  tests/Api.IntegrationTests/  repositories and endpoints on real PostgreSQL
```

## Decisions
| Topic | Choice | Reason |
| :--- | :--- | :--- |
| Dispatch | Endpoint calls the repository directly | A mediator adds a layer with no use yet |
| Repository | One small interface per area | Testable handlers, no generic `IRepository<T>` |
| Validation | FluentValidation in an endpoint filter | One place, standard `ValidationProblem` response |
| Errors | `TypedResults` and ProblemDetails | No exceptions for expected cases |
| Parameter limit | Reflection test | Enforced for every agent, no extra analyzer |
| Auth | Phase 2 | Endpoints stay unauthenticated and local only until then |

## Data
The database is filled from the local rules folder by an import step. No seed data in the repo.

## Slice order
1. `scaffold-backend` and the first migration.
2. Import datasheets from the local text files.
3. List factions, list units, get a datasheet.
4. Search rules text (PostgreSQL full-text search).
5. Ask a question (Ollama, `gemma4:12b`).
6. Phase 2: authentication and authorisation.
