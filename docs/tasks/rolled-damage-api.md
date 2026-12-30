---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/DatasheetReader.cs, API/src/Api/Features/Lessons/Attack.cs, API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Lessons/Scene.cs
read: API/src/Api/Features/Armies/RolledNumber.cs, API/src/Api/Features/Armies/Unit.cs, API/src/Api/Features/Lessons/Step.cs, API/src/Api/Features/Lessons/Say.cs, API/tests/Api.UnitTests/RolledDamageTests.cs, API/tests/Api.UnitTests/LessonTests.cs, docs/spanish.md
verify: cd API && dotnet build > ../.gemma/damage.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/damage.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/damage.log 2>&1 && git diff --quiet -- openapi && ! grep -qE "ThroughPerModel|Fallen\(int" src/Api/Features/Lessons/Attack.cs || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/damage.log; exit 1; }
---
Weapons whose damage is rolled, "D6" or "D3+1", are the last ones the attack lessons leave out. Teach them. The contract and the failing tests exist. Do not change a test.

The rule (05.04): each attack that gets through takes its own D from one model. So each of them rolls its own damage, and damage left over when a model falls is lost.

1. **`Attack.Roll`** fills `Damage` and `DamageDice`, after the save. Printed damage takes no die from `random`: saved lessons depend on it.
2. **`Attack.Take`** takes the damage off, model after model. It replaces `ThroughPerModel` and `Fallen(int)`: remove both, so there is one way to count.
3. **`DatasheetReader`**: rolled damage that `RolledNumber` can read is no longer a reason for `Later`. Damage it cannot read is: "Its damage could not be read. Check the datasheet file.", in both languages, like the one about the number of attacks.
4. **`Scene.Best`** compares weapons by their damage. For a rolled one that is its average, not 0.
5. **`AttackSteps`**: when the damage was rolled, a step comes before "Take off the damage": title "How much damage?", rule "05.04", `Look` with how many got through and the printed D, `Roll` with all the dice, `Together` false and no target, and a result that names the damage of each attack in order. The text says that every attack rolls its own, and what D3 or the plus mean when this weapon has them. Share the words with the step "How many attacks?" instead of writing them twice.
6. **"Take off the damage"** then uses these numbers. Its `Look`, explanation and help must be right for rolled damage: there is no fixed number of wounds for each model any more, so explain it one attack after the other. For printed damage every text stays as it is.

Texts in both languages with `T(...)`, short and plain, words from `docs/spanish.md`. At most 3 parameters per function.
