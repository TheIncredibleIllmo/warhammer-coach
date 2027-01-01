---
role: implementer
level: 2
edit: API/src/Api/Features/Opponents/EnemyGuide.cs, API/src/Api/Features/Opponents/OpponentFolder.cs, API/src/Api/Features/Armies/UnitGuide.cs
read: API/src/Api/Features/Opponents/GetOpponent.cs, API/src/Api/Features/Opponents/Opponent.cs, API/src/Api/Features/Opponents/PracticeOpponent.cs, API/src/Api/Features/Armies/ArmyPlan.cs, API/src/Api/Features/Armies/ArmyListReader.cs, API/src/Api/Features/Armies/Unit.cs, API/tests/Api.UnitTests/OpponentTests.cs
verify: cd API && dotnet build > ../.gemma/enemy.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*OpponentTests" --filter-class "*UnitGuideTests" --filter-class "*ArmyPlanTests" --filter-class "*ArchitectureTests" >> ../.gemma/enemy.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/enemy.log; exit 1; }
---
Fill in the two stubs. The contract is `GetOpponent.cs`, the tests are `OpponentTests.cs`. Change neither.

**`OpponentFolder.Load`:** for each `opponents/<id>/army-lists/*.txt` (the first one), read the sheets of `opponents/<id>/datasheets` with `DatasheetReader` and the list with `ArmyListReader.Read`. Name: from the list. No unit: leave it out. Order by id. None at all: the practice opponent. Read each sheet once.

**`UnitGuide`:** give `Target` the keywords of the unit, so `Allows` can look for VEHICLE and MONSTER instead of comparing with the sample vehicle. The four sample targets keep their results. Make the list behind `NotCounted` one function, and the unit stats usable from `EnemyGuide`. No copy of any formula.

**`EnemyGuide.For`:** `Danger` as its comments say, `WatchOut` and `Plays` word for word from the table in `docs/tasks/enemy-guide-texts.md`. Answers:
- Every unit of the army but characters, each name once, with `ArmyPlan.Damage`, by shooting or in combat, whichever is more. 0 damage is no answer.
- `Role` from `ArmyPlan.For`. `Wounds` is rounded (0 means less than one), at most the whole enemy unit.
- `NotCounted`: each ability once. Shooting: of all its guns. Combat: of the melee weapon that does the damage.
- The second unit only when it has something in `NotCounted` and at least half the damage of the first.
- `Weapon`: of its `Ready` weapons of that kind, the one with the most damage against this enemy.
