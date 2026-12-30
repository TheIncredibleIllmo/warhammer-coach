---
role: implementer
edit: API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/DatasheetReader.cs, API/src/Api/Features/Armies/ArmyListReader.cs, API/src/Api/Features/Armies/ArmyNotes.cs, API/src/Api/Features/Armies/PracticeArmy.cs
read: API/src/Api/Features/Armies/GetUnit.cs, API/src/Api/Features/Armies/Sheet.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Armies/KeywordLibrary.cs, API/src/Api/Features/Lessons/Attack.cs, API/tests/Api.UnitTests/UnitGuideTests.cs, API/tests/Api.UnitTests/ArmyTests.cs, docs/spanish.md
verify: cd API && dotnet build && dotnet test --project tests/Api.UnitTests
---
The player wants to understand every weapon and ability of a unit. The shapes and the route exist. Fill in the readers and `UnitGuide`. Do not change a test, a record or a route. Every text in both languages with `T("English", "español")`, short and plain, for somebody who has never played.

`DatasheetReader`
- `Weapon.RolledAttacks` and `RolledDamage` hold the printed text when it is not a plain number. `Abilities` holds the names in the brackets as printed.
- `Unit.Sheet`: all weapons; `Core` from CORE ABILITIES, split at commas; `Abilities` from ABILITIES and PSYCHIC ABILITIES; `Swaps` from WARGEAR OPTIONS.
- An ability starts at a line "Name: text", where the name starts with a capital and has at most 8 words. Lines after it belong to it: a line that starts with `•` goes on a new line, any other is joined with a space.
- A swap starts at `•`, which is left out. A line that starts with `-` belongs to the swap before it, on a new line, without its indent.

`ArmyListReader`: `Weapons` stays what the unit carries, `Sheet` keeps everything.

`ArmyNotes`: read `"abilities": { "name": "plain words" }` from the same file, ignoring case. Missing is fine.

`PracticeArmy`: each unit gets a `Sheet` with its own weapons. Give its weapons the printed `Abilities` that match their numbers ("RAPID FIRE 1", "BLAST 1", "TORRENT", "TWIN-LINKED", "SUSTAINED HITS 1"). Core "Deep Strike" for the Shield Squad and "Deadly Demise 1" for the Iron Walker, which also gets one invented ability and one invented swap. The Fire Spout gets rolled attacks "D6".

`UnitGuide.For(army, id)`
- Weapons: carried first, then the rest of the sheet with `Count` 0, each profile once, in the order of the sheet.
- `Stats` of a weapon: Range, A, BS or WS, S, AP, D. No Range for melee, no skill for Torrent. Of a unit: M, T, SV, INV if it has one, W, LD, OC. `Means` says in a few words what the number does.
- `InWords`: one sentence, such as "5 of them, 2 dice each. A 3 or more hits, up to 24\" away."
- `Keywords` and `Core` with `KeywordLibrary.Explain`. `Plain` from the notes of the army.
- `Against`: the average damage to four typical targets, always in this order: Light infantry T3 SV5+ W1, 10 models. Armored squad T4 SV3+ W2, 5 models. Heavy infantry T5 SV2+ INV4+ W3, 5 models. Big vehicle T10 SV3+ W12, 1 model. Say those numbers in the name of the target, short. Average = dice × chance to hit × chance to wound × chance that the save fails × damage, rounded to 1 decimal at the end. Damage of one attack never counts for more than the wounds of one model, so work out every result of a rolled damage ("D3+3" is 4, 5 or 6) and take the mean of the capped numbers. Dice: the mean of a rolled number, plus Blast, times `Count` (1 when it is 0). Torrent, Twin-linked, Blast and Sustained Hits count, as in `Attack.Average()`. Reuse `WoundDeck.Needed` and `SaveDeck.Needed`. `Best` is the highest number, and the first one on a tie; none when all are 0.
- `NotCounted`: printed abilities that would change these averages but are left out: Anti, Devastating Wounds, Lethal Hits, Lance, Heavy, Cleave, Rapid Fire and Melta (both only within half range). Not the others.

At most 3 parameters per function. If a number in a test looks wrong, say so and leave it.
