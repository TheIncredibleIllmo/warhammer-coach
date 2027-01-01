---
role: implementer
level: 2
tool: antigravity
edit: API/src/Api/Features/Armies/ArmyFolder.cs, API/src/Api/Features/Armies/ArmySource.cs, API/src/Api/Features/Rules/RuleBook.cs, API/src/Api/Features/Rules/GetRule.cs, API/src/Api/Program.cs
read: API/src/Api/Common/Library.cs, API/tests/Api.UnitTests/ArmyTests.cs, API/tests/Api.UnitTests/RuleBookTests.cs, API/AGENTS.md
verify: cd API && dotnet build src/Api -warnaserror && dotnet test --project tests/Api.UnitTests --filter-class "*ArmyTests" --filter-class "*RuleBookTests" --filter-class "*ArchitectureTests" --filter-class "*ArmyListTests" --minimum-expected-tests 30
---
Two classes read loose files. Move them onto the new `LibraryTexts` (in `Library.cs`, finished, do not change it). What the player sees stays exactly the same.

**`ArmyFolder`**
- The constructor takes only the logger. `Load(LibraryTexts texts, string? pasted = null)`, `LoadKnown(LibraryTexts texts, string? pasted)`, `DescribeFiles(LibraryTexts texts, bool all)`.
- A faction is the first part of a name: `faction/army-lists/x.txt`, `faction/datasheets/x.txt` or `.md`, `faction/army-notes.json`. Use `texts.In("faction/datasheets")` and `texts.Find(...)`. Keep the same order of files and every rule of `Find`, `ReadFiles` and `ReadNotes`.
- `Folder(...)`, `Default` and the two `catch` blocks go away: nothing here touches a disk now.

**`ArmySource`**
- It needs `Library` too, and three parameters are the limit. Put `ArmyFolder` and `Library` in a small record `ArmyFiles(ArmyFolder Folder, Library Library)`, registered in `Program.cs`.
- Read the texts once for each call and hand them on.

**`RuleBook`**
- A static class: `Read(string section, LibraryTexts texts)` looks in `texts.In("core-rules")`. `Find` stays as it is.
- `GetRule.Handle` becomes async and gets `Library library` and the `CancellationToken`. Remove the registration in `Program.cs`.

Update the comments that speak of a folder on this computer.
