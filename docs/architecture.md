# Architecture

```mermaid
flowchart TB
  player((Player)) --> ui
  subgraph aspire[Local stack, started by Aspire]
    ui[UI<br/>React, Vite :5173] -->|/api, proxied| api[API<br/>.NET 10]
    api --> db[(PostgreSQL<br/>Docker volume)]
  end
  api -. OpenAPI file at build .-> types[UI types and MSW mocks]
  types -.-> ui
  books[Your rulebooks,<br/>photos and scans] --> extractor[extractor, Python] --> blob[(Library<br/>private Azure storage)]
  blob --> api
  ollama[Ollama, gemma4:12b] -. next: ask a rule .-> api
```

## Five repos, one folder
`tools/setup.sh` clones the code into the shared repo, which ignores those folders. So one agent still sees everything, and each part has its own history, pull requests and pipeline.

```mermaid
flowchart LR
  shared[warhammer-coach<br/>rules, skills, tools, docs] --- api[api] & ui[ui] & e2e[e2e] & ex[extractor]
  api -->|openapi/Api.json| ui
  api & ui -->|merged to main| e2e
```

## How a player moves through the app
Routes are in `UI/src/routes`. The navigation has five tabs: Learn, Practice, Units, Stratagems, Settings.

```mermaid
flowchart TB
  home["/ Learn: next lesson"] --> lesson["/lesson/$id"]
  practice["/practice"] --> train["/train: cards for one skill"]
  train --> lesson
  units["/units: Units tab"] --> plan["/plan: jobs and checks"]
  units --> list["/list: paste your army"]
  units --> det["/detachments"]
  units --> bf["/battlefield"]
  units --> enemies["/enemies"] --> enemy["/enemies/$id"] --> lesson
  units --> unit["/units/$id: unit guide"]
  stratagems["/stratagems"]
  settings["/player: settings"]
  lesson -->|next lesson| lesson
```


## How a page gets its data
Rules and datasheets come from the library, never from the repo. Cards are in the API code. Progress and the saved lesson place are in PostgreSQL.

```mermaid
flowchart LR
  blob[("Library: private Blob account<br/>or a local folder")] --> lib["Library class<br/>in memory, looks at most once a minute"]
  db[("PostgreSQL")] --> repo["Repositories<br/>player, training, lessons"]
  lib --> slice["Slice in API/src/Api/Features<br/>computes the answer, returns Result"]
  repo --> slice
  slice -->|"JSON under /api"| client["Axios client<br/>UI/src/api/client.ts"]
  client --> query["TanStack Query<br/>UI/src/api/queries.ts"]
  query --> page["Page in UI/src/features"]
  page --> parts["Components, each with stories"]
  spec[("API/openapi/Api.json")] -. "npm run api:types" .-> types["UI/src/api/schema.d.ts"]
  types -.-> client
```

The library is a private Blob account when `Library:Account` is set, and a local folder when `Library:Folder` is set (`API/src/Api/Program.cs`).

## From a change to main
```mermaid
flowchart LR
  pr[Pull request<br/>auto-merge on] --> pipe[Azure pipeline<br/>build, unit and integration tests]
  pr --> cop[Claude reads<br/>the newest commit]
  cop -->|findings| fix[Fix, answer, resolve] --> pr
  pipe & cop --> ok{All green and every<br/>conversation resolved?}
  ok -->|yes| main[main] --> pack[Pipeline builds a package]
  main --> play[e2e pipeline plays the app]
```

| Pipeline | Does |
| :--- | :--- |
| `warhammer-coach-api-cd` | Build, unit tests, integration tests on PostgreSQL, contract is current |
| `warhammer-coach-ui-cd` | Types, lint, unit tests, story tests in a browser, build |
| `warhammer-coach-e2e-cd` | Starts the real app and plays it in both languages. Also after each merge in the API or the UI |
| `warhammer-coach-extractor-cd` | Unit tests |

- They run in Azure DevOps, project `colorly`, on the owner's own build agent, one at a time. When that computer is off, nothing merges.
- `main` publishes a package and stops there: there is no hosting yet, and hosting costs money.
- The Azure Pipelines app on GitHub needs access to each repo. Without it no pull request starts a pipeline, the check never arrives, and nothing merges.
- GitHub cannot see how severe a finding is. So the rule is stricter than "high and medium": every conversation must be resolved.
- The pipelines run code from pull requests, so no secrets or deployment steps belong in them. Builds of forks are off.

## Answering a card
```mermaid
sequenceDiagram
  participant P as Player
  participant R as Drill slice (Redux)
  participant A as API
  participant D as PostgreSQL
  P->>R: picks 4+
  R->>A: POST /api/training/answers
  A->>A: compares with the computed answer
  A->>D: moves the card's box, adds XP
  A-->>R: right or wrong, why, section
  R-->>P: reveals the die
  Note over R,A: after a drill, progress is fetched again
```

The question is sent without its answer, so the UI cannot get it wrong or leak it.

## Decisions
| Choice | Reason |
| :--- | :--- |
| OpenAPI file is the contract | The back end, the UI and three different agents can work apart; a mismatch fails `npm run api:check` at commit, and the end-to-end pipeline |
| Cards live in code, progress in the database | Cards are reviewed and tested like code |
| Texts of lessons in the API, texts of the app in the UI | Each side owns what it writes. `Accept-Language` keeps them in one language |
| HTTP only, local only | No certificates to trust. Shown outside the computer only through a private dev tunnel (`tools/tunnel.sh`) that needs a GitHub sign-in. Never anonymous, and no open network before auth exists |
| The rules texts live only in a private Blob Storage account | One place for every computer, old versions kept, under one US cent a month. Price: without internet the app has no texts and plays with the practice army. A local folder is the other source, for tests and the owner's computer. See [library.md](library.md) |
| Only the class `Library` reads them, and keeps them in memory | One reader to test. An architecture test refuses file access anywhere else |
| No vector database and no NoSQL | A few hundred texts are compared once, when they change. PostgreSQL can do it if a search field ever comes |
| The extractor is not behind an API | It uses the text recognition of the Mac, so it cannot run in a container or on the PC |
