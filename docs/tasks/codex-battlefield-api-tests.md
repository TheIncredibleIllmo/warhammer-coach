---
role: tester
level: 2
tool: antigravity
edit: API/tests/Api.IntegrationTests/LibraryPagesApiTests.cs
read: API/tests/Api.IntegrationTests/ExplainedApiTests.cs, API/tests/Api.IntegrationTests/ApiFixture.cs, API/tests/Api.UnitTests/CodexTests.cs, API/tests/Api.UnitTests/BattlefieldTests.cs, API/AGENTS.md
verify: cd API && test -f tests/Api.IntegrationTests/LibraryPagesApiTests.cs && dotnet build -warnaserror && dotnet test --no-build --project tests/Api.IntegrationTests
---
Write one new test class, `LibraryPagesApiTests`, for `GET /api/codex`, `GET /api/battlefield` and `GET /api/battlefield/maps/{id}` through the real API. Set up an invented library in a temporary folder and a host for it, as `GetScoutAsync` does in `ExplainedApiTests`. Delete the folder at the end.

The library holds one invented faction with a list (one unit that shoots, one that fights, one detachment, and a plan in the line below), its datasheets, a codex with two detachments, points, `core-rules/battlefield.json` with one table, and a small file as its map.

Test:
1. Codex: the detachment of the list comes first with `yours` true, its enhancement has the points, the other has `yours` false.
2. Battlefield: the plan, the mission, and the distance of a table with `home` `[10, 14]` is 20.
3. The map: status 200, content type `image/png`, and exactly the bytes of the file.
4. Status 404 for an unknown map, for `..%2Fbattlefield`, and for the name with `.png`.
5. With the practice army (the plain `api.CreateClient()`): both endpoints give 200 and empty lists.

Everything is invented: no name from a real game. Do not change product code; if a test fails because of it, say so.
