---
role: implementer
level: 2
edit: API/src/Api/Features/Battlefield/BattlefieldBook.cs, API/src/Api/Features/Armies/ArmyListReader.cs, API/src/Api/Features/Armies/ArmyFolder.cs
read: API/src/Api/Features/Battlefield/GetBattlefield.cs, API/tests/Api.UnitTests/BattlefieldTests.cs, API/src/Api/Features/Armies/ArmyNotes.cs, API/src/Api/Common/Library.cs, API/AGENTS.md
verify: cd API && dotnet build -warnaserror && dotnet test --no-build --project tests/Api.UnitTests
---
`GET /api/battlefield` shows which mission the player meets against each opponent, and how far it is to the middle of the table. Fill the stub `BattlefieldBook` and remove its two `#pragma` lines. The tests are the contract; do not change them.

**File:** `core-rules/battlefield.json`; in Spanish `battlefield.es.json` first, then the English one. Its shape is in the test. Read it strictly, like `ArmyNotes`: broken, or a required field missing, counts as no file.

**`ForAsync`**
- Matchups whose `yours` is `army.Disposition`; upper and lower case are the same. `Disposition` in the answer comes from `names`. No matchup: null and no matchups, but the secondaries stay.
- `Map` is the file name without folder and `.png`.
- `HomeDistance`: straight line from `home` to `Middle`, rounded to one decimal. No position, or one outside 44 by 60: null, and no `Reach`.
- `Reach`: each unit name once, with moves rounded up from the distance that is not rounded. No unit with a move of 0.

**`MapAsync`:** find the table whose map has exactly this name, then `library.OpenAsync` with the path from the file. Never build a path from `id`. Unknown: `Library.Missing`.

**`ArmyListReader.ReadList`:** `Disposition` is the next line with text after the detachments, unless it is a heading with points, or all capitals like `CHARACTERS`.

**`ArmyFolder`:** pass it on to the `Army`, from the list in use.

Simple code, no exceptions of our own, at most 3 parameters.
