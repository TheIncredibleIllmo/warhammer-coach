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
  books[Your rulebooks<br/>outside the repo] --> extractor[extractor, Python]
  extractor -. next: import .-> api
  ollama[Ollama, gemma4:12b] -. next: ask a rule .-> api
```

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
  Note over R,A: progress is fetched again for the home page
```

The question is sent without its answer, so the UI cannot get it wrong or leak it.

## Decisions
| Choice | Reason |
| :--- | :--- |
| OpenAPI file is the contract | The back end, the UI and three different agents can work apart; a mismatch fails `npm run check` |
| Cards live in code, progress in the database | Cards are reviewed and tested like code |
| HTTP only, local only | No certificates to trust. Do not expose it to a network before auth exists |
