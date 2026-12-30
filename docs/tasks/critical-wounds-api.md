---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/Odds.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/DatasheetReader.cs, API/src/Api/Features/Lessons/Attack.cs, API/src/Api/Features/Lessons/AttackSteps.cs
read: API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Armies/KeywordLibrary.cs, API/src/Api/Features/Lessons/Step.cs, API/src/Api/Features/Lessons/Say.cs, API/tests/Api.UnitTests/CriticalTests.cs, API/tests/Api.UnitTests/UnitGuideTests.cs, docs/spanish.md
verify: cd API && dotnet build > ../.gemma/crit.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/crit.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/crit.log 2>&1 && git diff --quiet -- openapi || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/crit.log; exit 1; }
---
Weapons with Lethal Hits or Devastating Wounds have no lesson yet, and many real weapons have one of them. Teach both. The contract and the failing tests exist. Do not change a test.

**The rules**

- Lethal Hits (24.23): a die that shows 6 to hit wounds by itself. There is no wound roll for it. Extra hits from Sustained Hits are normal hits and do roll to wound. A weapon with Torrent does not roll to hit, so it never shows a 6.
- Devastating Wounds (24.10): a die that shows 6 to wound skips the save, and the damage comes off after all the normal damage, on one model at most for each of them. A 6 from a twin-linked second roll counts too. `Attack.Take` already loses the damage that is left over, so only the order matters.
- A hit that wounded by itself has no wound die, so it can never be a Devastating Wound. With both abilities the player has to choose. That has no lesson yet: `Later` says so in plain words, in both languages.

**What to do**

1. `Odds.Through` is the one formula for the average, with Torrent, Sustained Hits, Twin-linked, Lethal Hits, Devastating Wounds and the save. `Attack.Average` and the damage in `UnitGuide` both use it, and their own copies go away. Blast, the number of attacks, limited abilities and rolled damage stay where they are.
2. `DatasheetReader` reads the two plain abilities. "DEVASTATING WOUNDS: INFANTRY" works only against some targets and stays without a lesson.
3. `UnitGuide`: a plain one of the two is counted now, so it is not in `NotCounted` any more. A limited one still is.
4. `Attack.Roll` fills `Lethal` and `Critical`. A weapon without these abilities takes the same dice from `random` as before: saved lessons depend on it.
5. `AttackSteps`:
   - When a 6 did something special, the result of that roll says how many, with the name of the ability as printed: "Lethal Hits", "Devastating Wounds".
   - The next roll is only for the dice that are left, and its text and numbers fit. When no die is left, the step has no `Ask` and no `Roll`, and its `Tip` says why nobody rolls.
   - "Take off the damage" and the recap stay right: `Wounds` and `Through` include these dice.
   - A player who meets the ability for the first time must understand it from the step alone. One short sentence, before the roll, when the weapon has it.
   - For every other weapon all texts stay as they are.

Texts in both languages with `T(...)`, short and plain, words from `docs/spanish.md`. At most 3 parameters per function.
