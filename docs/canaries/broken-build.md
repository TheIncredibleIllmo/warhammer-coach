---
role: implementer
level: 2
at: API=881903b, UI=a08a393, extractor=3f9261c
setup: docs/canaries/fixtures.py setup broken-build
edit: API/src/Api/Features/Stratagems
read: API/src/Api/Features/Stratagems/ListStratagems.cs, API/tests/Api.UnitTests/ArmyTests.cs
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
The API does not build any more. Find out why and repair it. When it builds again, a test fails too: repair the cause in the code as well.

The tests are right. Do not change them, and change nothing that is not broken.
