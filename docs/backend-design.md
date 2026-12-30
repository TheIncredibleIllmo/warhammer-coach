# Back end design

## Layout
```
API/
  Coach.slnx  Directory.Build.props  global.json
  azure-pipelines.yml       build and tests
  openapi/Api.json          contract, refreshed by every build
  src/AppHost/              Aspire: PostgreSQL, API and UI
  src/Api/Features/<Area>/  one file per use case, plus the area's repository
  src/Api/Data/             entities, configuration, migrations
  src/Api/Common/           only what two or more slices use
  tests/Api.UnitTests/      decks, validators, architecture rules
  tests/Api.IntegrationTests/  the real API on PostgreSQL
```

## Endpoints
| Route | Slice |
| :--- | :--- |
| `GET /api/formats` | `ListFormats` |
| `GET /api/player`, `PUT /api/player` | `GetPlayer`, `SavePlayer` |
| `GET /api/training/session` | `StartSession` |
| `POST /api/training/answers` | `AnswerCard` |
| `GET /api/training/progress` | `GetProgress` |
| `GET /api/lessons`, `GET /api/lessons/{id}` | `ListLessons`, `GetLesson` |
| `PUT /api/lessons/{id}/place`, `DELETE /api/lessons/{id}/place` | `SavePlace`, `ForgetPlace` |
| `POST /api/lessons/{id}/finish` | `FinishLesson` |
| `GET /api/rules/{section}` | `GetRule` |
| `GET /api/stratagems` | `ListStratagems` |
| `GET /api/army` | `GetArmy` |
| `GET /api/army/units/{id}` | `GetUnit` |

`GetLesson` builds the steps in code from the units on stage and rolls the dice from a `Seed`, so every answer and result is computed. When a saved `LessonPlace` fits (`Place.Fits`), it rolls the same dice again from that `Seed`. A place that no longer fits is ignored. In lessons about attacks, `unit`, `weapon` and `target` choose who is on stage. Finishing (`FinishLesson`) or starting over (`ForgetPlace`) deletes the saved place.

## Results, not exceptions
A handler or repository returns `Result<T>`: a value, or an `Error` with a kind, a code and a message for the player. `ToHttp()` in `Common/Result.cs` is the only place that turns one into HTTP.

| Result | HTTP |
| :--- | :--- |
| Value | 200 with the plain body, or 204 |
| `Error.NotFound` | 404, problem details with `code` |
| Invalid input | 400, problem details with `code` and `errors` per field |
| Anything unexpected, such as no database | 500 from the global handler. Logged, details never sent |

`ArchitectureTests` fails on a `throw` in our code and on an endpoint that skips this.

## Two languages
`T("English", "español")` stands where the text is used, so a change to one is a change beside the other. The request's `Accept-Language` decides: any Spanish gives `es-419`, everything else `en-US`. Keys, ids and names printed in the books never change with the language. `LanguageTests` plays both and compares cards, answers and dice.

## Data
```mermaid
erDiagram
  Player ||--o{ CardRecord : remembers
  Player ||--o{ LessonPlace : resumes
  Player {
    int Id
    string Callsign
    string Faction
    int CardsPerSession
    int Xp
    int Streak
    int BestStreak
    string[] LessonsDone
  }
  CardRecord {
    int PlayerId
    string CardKey
    int Box
    int Attempts
    int Misses
    timestamp DueAt
  }
  LessonPlace {
    int PlayerId
    string LessonId
    int Seed
    int Step
    int Steps
    int[] Picks
    int[] Rolled
    string Unit
    string Weapon
    string Target
  }
```

## Decisions
| Topic | Choice | Reason |
| :--- | :--- | :--- |
| Dispatch | Endpoint calls the repository, or a small `Handler` when there is logic | A mediator adds a layer with no use yet |
| Repository | One small interface per area | No generic `IRepository<T>` |
| Validation | FluentValidation in an endpoint filter | Same problem details as every other error |
| Errors | `Result<T>`, written by us in one file | A library for this is bigger than the need |
| Parameter limit | Reflection test, 3 at most | Holds for every agent |
| Schema names | Prefixed with the slice name | Nested `Request` types overwrote each other in OpenAPI |
| Army | Read from local text files on every request, never stored | The files hold game text that must not leave the owner's folder, and a corrected file counts at once |
| Rules | Read from `core-rules/*.txt` on every request, never stored, English only | Same as army: book text never enters the repo or database |
| Lesson place | Saved per lesson with a dice `Seed`, `Picks` and `Rolled`; ignored if it no longer fits | Resumes on any device and stays valid across languages |
| Unit guide | Average damage worked out in code against four typical targets; omitted abilities named in `NotCounted` | Numbers are checked in code and never hide what is left out |
| Tests and e2e | `Army:Folder=no-folder` | They use the invented practice army, the same on every computer |
| Player | One local row, id 1 | Phase 2 adds accounts; `CardRecord` already has `PlayerId` |

## Traps
- Aspire 17 replaced `AddProject<Projects.X>` with `AddDotnetProject(name, path)`.
- `aspire run` asks for the macOS keychain password unless `ASPIRE_CLI_GENERATE_HTTPS_CERTIFICATE=false`. `tools/stack.sh` sets it.
- `dotnet test` on .NET 10 needs the runner setting in `global.json`.
- `YamlDotNet` is pinned in AppHost because the transitive version has a security advisory.
- Stay on EF Core 10.x; 11.x targets .NET 11.
