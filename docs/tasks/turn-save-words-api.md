---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/AttackSteps.cs, API/tests/Api.UnitTests/TurnAttackWordsTests.cs
read: API/tests/Api.UnitTests/PlayTurnTests.cs, API/src/Api/Features/Lessons/Attack.cs, docs/wording.md
verify: cd API && test -f tests/Api.UnitTests/TurnAttackWordsTests.cs && dotnet build -warnaserror > ../.gemma/save.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/save.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/save.log; exit 1; }
repeat: cd API && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*TurnAttackWordsTests"
---
In the lesson `play-turn` a beginner cannot follow the save. `AttackSteps.Rolls` removes the question, and with it the only text that says what number the enemy needs and why. Every text is `T("English", "Spanish")`, Mexican Spanish. "dice", never "die". Change no existing test.

In the save step that `Rolls` returns (not in `For`):
1. Its text ends with the explanation the question had (`Ask.Why` of the step before `Ask` is removed), then: "Each wound that gets through does {D} damage, and one model has {W} wounds. A hurt model stays hurt." / "Cada herida que pasa hace {D} de daño, y una miniatura tiene {W} heridas. Una miniatura herida sigue herida." {D} is the printed damage (`RolledDamage` when set). For 1: "1 wound" / "1 herida".
2. Its `Look` gets two more entries: weapon, "Damage (D)" / "Daño (D)"; target, "Wounds (W)" / "Heridas (W)", `Enemy = true`.
3. Its table rows have no `Applies`.

For both `For` and `Rolls`:
4. When nothing wounds, the wound roll result does not say that the opponent tries to stop them.
5. When the target has no save at all, the save text does not say that the opponent makes save rolls: "You caused N wounds. Your opponent cannot save them." / "Causaste N heridas. Tu rival no puede salvarlas." (1: "1 wound … save it", "1 herida … salvarla").
6. Singular: never "all 1 get through" or "pasan las 1".

Tests, `TurnAttackWordsTests`: build attacks like `PlayTurnTests` does, over many seeds, and assert 1 to 6 in both languages.
