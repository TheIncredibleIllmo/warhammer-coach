---
name: write-tests
description: Write xUnit v3 tests for validators, handlers and repositories. Use when adding or fixing tests.
---

# Tests

- `tests/Api.UnitTests`: validators and pure logic. No database, no Docker. Pattern: `ListUnitsValidatorTests.cs`.
- `tests/Api.IntegrationTests` (create with the first repository test): `Testcontainers.PostgreSql` plus `WebApplicationFactory<Program>`. Never the EF in-memory provider. Needs Docker.
- One behaviour per test, named `Rejects_page_size_over_100`. Use `[Theory]` for input variations.
- Test data is invented. Never paste rules or datasheet text into a test.
- `ArchitectureTests` must keep passing. Fix the code, not the test.

Run: `dotnet test --project tests/Api.UnitTests` inside `API/`.
