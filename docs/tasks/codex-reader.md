---
role: implementer
level: 2
tool: codex
edit: API/src/Api/Features/Codex/CodexReader.cs, API/src/Api/Features/Armies/ArmyFolder.cs
read: API/src/Api/Features/Codex/GetCodex.cs, API/tests/Api.UnitTests/CodexTests.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Stratagems/ListStratagems.cs, API/AGENTS.md
verify: cd API && dotnet build -warnaserror && dotnet test --no-build --project tests/Api.UnitTests
---
`GET /api/codex` shows the detachments of the player's codex. Fill the stub `CodexReader.For`. The tests are the contract; do not change them.

**Files:** in the folder `army.Faction`, the text whose name ends with `codex-detachments.md` and the one that ends with `points.md`. No faction or no codex: an empty answer.

**Codex**
- Each part starts at `## NAME`. The name ends at the first run of three spaces; page marks in `[...]` are never shown.
- A part with a line `Detachment rule, NAME: text` is a detachment. Any other part is an army rule, with its text as printed.
- Enhancements: lines `- Name: text`, up to the line `Stratagems`. The text may hold more colons.
- Stratagems: blocks between empty lines. First line `NAME, 1CP`, perhaps with ` (cut off)` or without the number, then `When:`, `Target:` and `Effect:`. A block without all of them is left out.
- Names in capitals become normal names: every word, also after a hyphen, starts with a capital; `a an and for from in of on the to with` stay small, except at the start.

**Points:** `Name: 20` under `## Enhancements, <detachment>`.

**Notes:** `army.Notes` gives `Means` and `Example` by name, and `Advice` through `ListStratagems.Advise`. Upper and lower case are the same.

**`ArmyFolder`:** set `Faction`, and `Detachments` from the list in use, pasted or from the library: split at ` and ` and commas.

Simple code, `[GeneratedRegex]`, no exceptions, at most 3 parameters.
