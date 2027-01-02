---
role: implementer
level: 2
tool: codex
edit: API/src/Api/Features/Armies/UsualDamage.cs, API/src/Api/Features/Armies/UnitGuide.cs
read: API/tests/Api.UnitTests/UsualDamageTests.cs, API/src/Api/Features/Armies/Odds.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/RolledNumber.cs, API/src/Api/Features/Armies/Unit.cs
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --filter-class Api.UnitTests.UsualDamageTests --filter-class Api.UnitTests.ArchitectureTests
---
The unit page says "Usually removes 3 of 5 models". Work that number out from the chance of every result: no random numbers, no average.

`UsualDamage.Removed(weapon, target)` is a stub. `UsualDamageTests` is the specification.

1. `UnitGuide.Against(weapon, target)` gives the weapon with the abilities that count against this target. Null, or numbers that cannot be read (`RolledNumber.Parse` gives null, or a skill outside 2 to 6 without Torrent): the answer is 0. You may make the private `Readable(Weapon)` there `internal`: that is the only change allowed in `UnitGuide.cs`, so tell me instead if you need more.
2. One attack dice: the same rules as `Odds.Through`. Work out how many of its hits get through, as a chance for 0, 1, 2 and so on: a normal hit gives one try to wound. A 6 to hit gives one try, or a wound without a wound roll when Lethal, and one more try for each Sustained Hit. Torrent always gives one try.
3. The number of attack dice: each of `Math.Max(1, Count)` weapons rolls its own `RolledAttacks`, or has `Attacks`. Each also gets `Blast` dice for every full 5 models in the target.
4. Give out the damage one attack after another. An attack hurts the model that already lost wounds. What is more than that model has left is lost. Stop when the target is gone. `RolledDamage` counts with the chance of each number.
5. The answer is the largest number that goes in at least half of all cases: whole models when the target has several, otherwise wounds. Mind rounding: compare with 0.5 minus a tiny margin.

Small functions, at most 3 parameters each, a short comment where the rule is not obvious. It must stay fast: a few milliseconds for 60 dice.
