---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/KeywordExamples.cs
read: API/tests/Api.UnitTests/KeywordExampleTests.cs, API/src/Api/Features/Armies/KeywordLibrary.cs, API/src/Api/Features/Armies/GetUnit.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Armies/RolledNumber.cs, docs/spanish.md
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
A new player reads "SUSTAINED HITS 1" and has no idea. Build one small case with the real numbers of the weapon: `public static class KeywordExamples` with `public static GetUnit.Example? For(string printed, Weapon? weapon)`.

`KeywordExampleTests.cs` is the specification. Beyond it:

- The number of an ability and the "ANTI-" spelling are read as in `KeywordLibrary.Explain`; share that parsing instead of copying it (you may add an internal method to that class: tell me if you need to edit it, or keep the parsing in the new file).
- Totals count every carried weapon: attacks × `Math.Max(1, Count)`. Rolled attacks are printed as they are for one weapon ("D6+1 dice"), and as "5 × D6 dice" for more. Bars use the average and the text says so.
- `Text` is one or two short sentences: name the weapon, say what the picture shows, and what the player should do with it. Notes on dice are 2 to 4 words. Say "1 die", "2 dice".
- Facts, each from the core rules. Heavy: unengaged, not set up this turn, no model moved more than 3". Lance: the unit charged this turn. Precision: a visible character in the target unit. Close-quarters and Pistol: shoot while in combat, only at the unit it fights, unless it advanced. Assault: shoot after an advance, only with these weapons. Hazardous: a 1 or 2 costs 1 mortal wound, 3 when every model is a monster or vehicle. Stealth: enemy BS is 1 worse. Firing Deck: the unit inside then does not shoot itself this turn. Extra Attacks: this weapon and one other.
- If a fact is not here or in `KeywordLibrary`, do not write it.
- English and Spanish with `T(...)`. Never a language model, never a guess: null instead.
