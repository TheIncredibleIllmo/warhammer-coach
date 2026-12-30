---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/RolledNumber.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/DatasheetReader.cs, API/src/Api/Features/Lessons/Attack.cs, API/src/Api/Features/Lessons/AttackSteps.cs
read: API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Lessons/Step.cs, API/src/Api/Features/Lessons/Say.cs, API/tests/Api.UnitTests/RolledAttacksTests.cs, API/tests/Api.UnitTests/LessonTests.cs, API/tests/Api.UnitTests/DatasheetReaderTests.cs, docs/spanish.md
verify: cd API && dotnet build > ../.gemma/rolled.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/rolled.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/rolled.log 2>&1 && git diff --quiet -- openapi && ! grep -q "Outcomes(string" src/Api/Features/Armies/UnitGuide.cs || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/rolled.log; exit 1; }
---
Many real weapons roll for their number of attacks, "D6" or "2D6+1". The attack lessons leave them out today. Teach them. The contract and the failing tests exist. Do not change a test.

The rule (01.05): roll the stated number of dice and add them up. D3 is one D6 halved, rounded up. Then add the stated number. Each weapon rolls for itself.

1. **`RolledNumber`**: fill it in. At most 9 dice and a `Plus` of at most 20; anything else was misread. `UnitGuide` has its own reading of these numbers (`Outcomes(string, int)`, `Roll()`): replace it by `RolledNumber`, so it exists once. The averages in the unit guide stay the same.
2. **`DatasheetReader`**: a rolled number of attacks that `RolledNumber` can read is no longer a reason for `Later`. One it cannot read is: "Its number of attacks could not be read. Check the datasheet file." in both languages, like the one about the skill. Rolled damage keeps its reason: its lesson comes later.
3. **`Attack`**: `RollAttacks` rolls once for each weapon. `Dice` uses `Rolled` when it is there: the dice, plus `Plus` and Blast for each weapon. `Average()` is the average before anything is rolled, so it uses the average number of attacks. A weapon with a printed number takes no die from `random`: saved lessons depend on it.
4. **`AttackSteps.For`**: rolls the attacks first. When they were rolled, the first step is new: title "How many attacks?", rule "01.05", `Look` with the weapons and the printed A, `Roll` with `Together = true`, all the dice, and a result in words. Its text explains in plain words what D6, D3 and the plus mean, only as far as this weapon needs it. The step "Count your dice" comes after it and uses the result: its numbers, explanation and help must be right for rolled attacks too, for one weapon and for several. Every option must be believable, and never negative.

Texts in both languages with `T(...)`, short and plain, words from `docs/spanish.md`. At most 3 parameters per function.
