---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Lessons/Say.cs, API/src/Api/Features/Lessons/Content/MoveLesson.cs, API/src/Api/Features/Lessons/Content/FirstTurnLesson.cs, API/src/Api/Features/Lessons/Content/UnitLesson.cs
read: API/tests/Api.UnitTests/TurnNumbersTests.cs, API/src/Api/Features/Lessons/Turn.cs, API/src/Api/Features/Lessons/Attack.cs, docs/wording.md
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --no-build
---
A beginner played the lesson `play-turn` and missed numbers. `TurnNumbersTests` holds the exact words in both languages: take them from there.

1. **Range.** The first step of the shooting gets one more `Look`, after the ones it has: the range of the weapon, with the distance of this shot in the explanation.
2. **They hit back.** The rows for hits, wounds and saves also say which number was needed. When nobody rolled because nothing was left from the row before, only the count stands there.
3. **Short names.** In each `Look` of all lessons the label `M` becomes "Move (M)" / "Movimiento (M)", and `AP` becomes "Armor Penetration (AP)" / "Penetración de Armadura (AP)". Put both words once into `Say.cs`. Leave the `Row` tables and the unit cards as they are.
4. **Two moves.** "Take your objective" gets a `Table` with one row for each move.
5. **The charge odds.** The title "Is it worth the risk?" promised a choice that does not exist. New title and one more sentence at the end of the text.

Change no test and nothing else in the texts.
