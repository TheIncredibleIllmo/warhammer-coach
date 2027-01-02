---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/KeywordExamples.cs
read: API/tests/Api.UnitTests/KeywordExampleTests.cs, API/src/Api/Features/Armies/GetUnit.cs, API/src/Api/Features/Armies/KeywordLibrary.cs, docs/wording.md, docs/spanish.md
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --filter-class Api.UnitTests.KeywordExampleTests --filter-class Api.UnitTests.PracticeExamplesTests --filter-class Api.UnitTests.ArchitectureTests
---
Bars showed a number without saying what it counts. An example now shows a worked sum: `Example.Sums`, a list of `ExampleSum(When, Parts, Result)`. `KeywordExampleTests` is the specification for the English words.

1. **BLAST, CLEAVE:** three sums, for 4, 5 and 10 enemy models. `Text`: "Count the models in the enemy unit before you roll." CLEAVE adds "Aim all attacks at that one unit."
2. **TORRENT:** one sum. `Text` names the weapon: "Every attack with Flamer hits. Roll those hits to wound." When the weapon has Blast, add: "Against 5 or more models, first add the extra dice from BLAST."
3. **RAPID FIRE, MELTA:** keep the distance drawing and add two sums, close and far. The text no longer talks about an image: "Measure the distance to the target before you roll." for both.
4. **HEAVY, LANCE:** the second dice shows the sum in its note, as the tests say: "2 + 1 = 3: hit". The first dice says "2: miss" and "3: no wound".
5. **DEEP STRIKE, INFILTRATORS:** the text repeats the explanation. New text for both: "Measure to the closest enemy model before you place the unit." Keep the drawing. **LEADER:** no example any more.
6. A limited ability, such as "NON-MONSTER/VEHICLE", uses `KeywordLibrary.Kinds` for the kinds of targets, so no codes stand in the text.
7. Delete what nobody uses any more, such as an average that only the bars needed.

Spanish: "Le disparas a 5 miniaturas enemigas", "Atacas a 5 miniaturas enemigas", "3 ataques + 1 por BLAST", "(3 ataques + 1 por BLAST) × 5 armas", "4 dados", "El blanco está a 12\" o menos", "El blanco está más lejos", "3 impactos", "Disparas con una", "Disparas con las 5", "2 + 1 = 3: impacta". Count right: "1 attack", "1 ataque", "1 hit", "1 impacto". Say "dice", never "die".
