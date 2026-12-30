---
role: tester
level: 2
edit: API/tests/Api.UnitTests/DatasheetReaderTests.cs, API/src/Api/Features/Armies/DatasheetReader.cs
read: API/tests/Api.UnitTests/ArmyTests.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Armies/Sheet.cs, extractor/extract_datasheet.py
verify: cd API && dotnet build > ../.gemma/sheets.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/sheets.log 2>&1 && [ $(grep -cE "\[(Fact|InlineData)" tests/Api.UnitTests/DatasheetReaderTests.cs) -ge 12 ] || { grep -E "error|^failed|Assert|Expected|Actual|Exception" ../.gemma/sheets.log; exit 1; }
---
`DatasheetReader` reads text files that a model wrote from photos, so they are often a little wrong. Its tests in `ArmyTests.cs` only cover good files. A pasted list now reads every datasheet of every faction, so one bad file must never break the app.

Create `DatasheetReaderTests.cs` with invented units, never text from a real datasheet. Cover at least 12 cases, for example: Windows line endings; empty text; only a name; a line of numbers with one missing, with a dash, or far too big for an `int`; a weapon without range, with "N/A" as skill (it always hits), with rolled attacks and damage such as D6+2; no weapons at all; keywords missing or in lower case; an invulnerable save there and not there; the same weapon twice; a long run of spaces or odd bullets.

First read how the extractor writes these files, so the cases are real. For each case say what the player should get: a unit with the numbers that are sure, or null. Never an exception, never a guessed number.

When a case shows a real fault, correct `DatasheetReader` as small as possible. Our code never uses `throw`, and expected problems are never exceptions. Leave correct behavior alone, and say which faults you found.
