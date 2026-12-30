---
name: write-tests
description: "Write xUnit v3 tests for the API: decks, validators, handlers and repositories. Use when adding or fixing tests in API/."
---

# API tests

- `tests/Api.UnitTests`: validators and pure logic. No database, no Docker. Pattern: `DeckTests.cs`.
- `tests/Api.IntegrationTests`: the real API on PostgreSQL in Docker. Pattern: `TrainingTests.cs`. Never the EF in-memory provider.
- One behaviour per test, named as a sentence: `A_miss_brings_the_card_straight_back`. Use `[Theory]` for boundaries.
- A `Result`: `.Must()` gives the value or fails the test, `.MustFail()` gives the error.
- Tests read English. For Spanish wrap the call: `In(Language.Spanish, () => ...)`. `LanguageTests` already compares every card and lesson.
- Pass time in; never read the clock in a test.
- Test data is invented. Never paste rules or datasheet text.
- `ArchitectureTests` must keep passing. Fix the code, not the test.

Run inside `API/`: `dotnet test --project tests/Api.UnitTests`, and `dotnet test --project tests/Api.IntegrationTests` with Docker running.
