---
role: implementer
level: 2
edit: API/src/Api/Program.cs, API/openapi/Api.json
read: API/src/Api/Features/Lessons/SavePlace.cs, API/src/Api/Common/Result.cs, API/tests/Api.IntegrationTests/PlaceTests.cs
verify: cd API && dotnet build > ../.gemma/strict.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/strict.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/strict.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/strict.log; exit 1; }
---
A body with `"picks": null` answers 500 today, because the JSON reader puts null where the type does not allow it. It must answer 400 like any other invalid input. The failing test is `A_body_with_null_where_a_list_belongs_is_invalid` in `PlaceTests.cs`. Do not change it.

Set the option of `System.Text.Json` that respects nullable annotations, beside `NumberHandling` in `Program.cs`. It has to hold for all endpoints. `Api.json` is written by the build: keep whatever the build writes, and never edit it by hand. If the option changes more in the contract than nullability, stop and say so.
