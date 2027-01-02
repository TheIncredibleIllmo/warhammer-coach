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
| `GET /api/codex` | `GetCodex` |
| `GET /api/battlefield` | `GetBattlefield` |
| `GET /api/battlefield/maps/{id}` | `GetBattlefieldMap` |
| `GET /api/army` | `GetArmy` |
| `GET /api/opponents`, `GET /api/opponents/{id}` | `ListOpponents`, `GetOpponent` |
| `GET`, `PUT`, `DELETE /api/army/list` | `GetArmyList`, `SaveArmyList`, `ForgetArmyList` |
| `GET /api/army/plan` | `GetPlan` |
| `GET /api/army/swaps` | `GetSwaps` |
| `GET /api/army/units/{id}` | `GetUnit` |

`GET /api/army/list` describes the list and its known units. `PUT` saves pasted text and returns the description. `DELETE` forgets the pasted list.

`GetLesson` builds the steps in code from the units on stage and rolls the dice from a `Seed`, so every answer and result is computed. When a saved `LessonPlace` fits (`Place.Fits`), it rolls the same dice again from that `Seed`. A place that no longer fits is ignored. In lessons about attacks, `unit`, `weapon` and `target` choose who is on stage. Finishing (`FinishLesson`) or starting over (`ForgetPlace`) deletes the saved place.

`play-turn` is different: `Turn.Play` plays the whole turn once, and the steps are written from it, so a later number always follows from an earlier one. Each step carries a `Strip`: places in inches, moves, and one measured distance.

`Odds.Through` is the shared formula for wounds through per attack die in lessons and unit pages. Lessons multiply it by the average number of attacks. The plan, the enemy pages and the list ideas also account for damage and the target's wounds.

`UsualDamage.Removed` answers for unit pages. It works out the chance of every result, one attack after another: the hurt model first, and what is left over after a model is removed is lost. The answer is the largest number that goes in at least half of all cases, so it never passes what the target has.

`RolledNumber` reads D3 or D6, with an optional count from 1 to 9 and an optional addition up to 20, such as `2D6` or `D3+3`. It rejects other forms. It throws a D6 for each die; for a D3 it halves the result and rounds up. Attacks are rolled once per weapon; damage is rolled once per wound that gets through. The addition is applied to each roll.

## Army plan
`ArmyPlan` gives the first job that fits, in order:

1. **Lead:** character. **Carry:** transport.
2. **Hunt:** highest average damage against a big vehicle among non-characters and non-transports, at least 3 wounds. Ties all get the job.
3. **Hold:** highest total objective control among the remaining non-characters and non-transports. Ties all get the job.
4. **Fight:** more damage in combat than shooting against an armored squad. **Shoot:** otherwise, including ties.

The four checks are our own rule of thumb, not rules of the game:

| Question | Covered when |
| :--- | :--- |
| Stop a big vehicle | The units' best shooting or combat averages add up to at least 12 wounds |
| Clear a crowd | Those best averages against light infantry add up to at least 20 wounds |
| Hold several objectives | At least 3 non-character units have objective control above 0 |
| Get far quickly | At least 1 unit has Deep Strike, is a transport or moves at least 10" |

Damage assumes everything is in range. The check compares unrounded averages and shows rounded numbers. It lists up to three helpful unit names.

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
  Player ||--o| SavedList : saves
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
  SavedList {
    int PlayerId
    string Text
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
| Army | `ArmySource` supplies every use of the army: pasted list, else list file, else practice army. Datasheets come from the `Library`, which looks for changes once a minute. | The pasted list is stored in `SavedList`; the files stay in the owner's [library](library.md) |
| Rules | Read from `core-rules/` in the `Library`, kept in memory only, English only | Same as army: book text never enters the repo or database |
| Lesson place | Saved per lesson with a dice `Seed`, `Picks` and `Rolled`; ignored if it no longer fits | Resumes on any device and stays valid across languages |
| Unit guide | Opens for a known unit even when the list cannot be used for lessons. What a weapon usually removes is worked out in code; omitted abilities are named in `NotCounted` | See [when lessons use the practice army](product.md#the-players-army) |
| Tests and e2e | No `Library:Account`. A test may name a `Library:Folder` with invented texts | They use the invented practice army, the same on every computer |
| Player | One local row, id 1 | Phase 2 adds accounts; `CardRecord` already has `PlayerId` |

## Traps
- Aspire 17 replaced `AddProject<Projects.X>` with `AddDotnetProject(name, path)`.
- `aspire run` asks for the macOS keychain password unless `ASPIRE_CLI_GENERATE_HTTPS_CERTIFICATE=false`. `tools/stack.sh` sets it.
- `dotnet test` on .NET 10 needs the runner setting in `global.json`.
- `YamlDotNet` is pinned in AppHost because the transitive version has a security advisory.
- Stay on EF Core 10.x; 11.x targets .NET 11.
