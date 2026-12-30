---
edit: API/src/Api, API/tests, API/openapi
read: docs/specs/dice-duel.md, API/src/Api/Features/Training/AnswerCard.cs, API/src/Api/Features/Training/Decks/SaveDeck.cs
verify: cd API && dotnet build && dotnet test --project tests/Api.UnitTests && dotnet test --project tests/Api.IntegrationTests
---
Implement the "API" section of `docs/specs/dice-duel.md`, with its tests. Use the `new-slice` skill. Do not touch the UI. No migration is needed.
