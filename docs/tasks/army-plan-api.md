---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/ArmyPlan.cs, API/src/Api/Features/Armies/UnitGuide.cs
read: API/src/Api/Features/Armies/GetPlan.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Armies/PracticeArmy.cs, API/tests/Api.UnitTests/ArmyPlanTests.cs, API/tests/Api.UnitTests/UnitGuideTests.cs, docs/spanish.md
verify: cd API && dotnet build > ../.gemma/plan.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/plan.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/plan.log 2>&1 && git diff --quiet -- openapi tests || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/plan.log; exit 1; }
---
Fill in `ArmyPlan`: how to play the player's list. The contract is `GetPlan.cs`, the tests are in `ArmyPlanTests.cs`. Do not change either.

**Damage.** `UnitGuide.Against` works out the average damage of one weapon against four targets. Take out of it one function for one weapon and one `Target`, and let `Against` use it, so the numbers exist once. `ArmyPlan.Damage(unit, target, melee)` adds up what the unit carries (`Weapons`, not the sheet):
- Shooting: the sum of all weapons, all in range. Profiles of one weapon ("Gun - low", "Gun - high") count once, with the better one.
- Fighting: only the best melee weapon, because each model fights with one.
- A weapon with numbers the unit guide cannot read counts 0. `UnitGuide.For` knows which. Never an exception.

**Jobs**, the first that fits, in the order of the enum: a character leads; a transport carries; the unit with the most damage against `BigVehicle` (shooting or fighting, whichever is more) among the rest hunts, when that is at least 3 of its 12 wounds; the units with the highest `Control` among the rest hold; then fight or shoot, by which damage against the armored squad is higher.
`Why` is one sentence with the numbers that decided it. `Do` is one or two sentences of advice for a beginner: what to do with the unit, and what to keep it away from. Only general advice that follows from the job. No rules, distances or stratagems that are not in the data.

**Checks**, in this order, `Units` with the three best names at most, each name once, only units that really help:
1. Big vehicle: all units once, each with its better way, take at least 12 wounds in one turn.
2. Crowd: the same against light infantry, at least 20, which is two squads of 10.
3. Objectives: at least three units that are no characters and have `Control` above 0, so you can be in three places at once.
4. Reach: at least one unit with DEEP STRIKE, TRANSPORT or a Move of 10 or more.

`Answer` names the numbers in plain words. When it is not covered it says what to do about it with this list, for example to shoot one target with everything.

Round damage to whole numbers in the texts and compare unrounded ones. All texts in English and Spanish with `T(...)`, simple words, short sentences, words from `docs/spanish.md`. At most 3 parameters per function.
