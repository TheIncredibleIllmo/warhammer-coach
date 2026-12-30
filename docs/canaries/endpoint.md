---
role: implementer
level: 2
at: API=881903b, UI=a08a393, extractor=3f9261c
setup: docs/canaries/fixtures.py setup endpoint
edit: API/src/Api/Features/Stratagems/GetStratagem.cs, API/src/Api/Program.cs, API/openapi/Api.json
read: API/src/Api/Features/Rules/GetRule.cs, API/src/Api/Features/Rules/RuleBook.cs, API/src/Api/Features/Stratagems/Stratagem.cs, API/src/Api/Features/Stratagems/ListStratagems.cs, API/tests/Api.UnitTests/GetStratagemTests.cs
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests && grep -q '"getStratagem"' openapi/Api.json && grep -q "/stratagems/{id}" openapi/Api.json
---
Add `GET /stratagems/{id}`: one of the stratagems every army has (`Stratagem.All`), by its id.

- A new slice `GetStratagem` next to `ListStratagems`, in the form of `GetRule`: name `getStratagem`, tag `Stratagems`, 404 in the contract.
- `public static Result<Stratagem> Find(string id)` does the work. The id has to match exactly.
- An unknown id is an error of the kind `NotFound`, with a message in English and Spanish. Look at how `RuleBook` makes its errors.
- `openapi/Api.json` is written by the build. Do not edit it by hand.
- The tests in `GetStratagemTests.cs` exist and must pass unchanged.
