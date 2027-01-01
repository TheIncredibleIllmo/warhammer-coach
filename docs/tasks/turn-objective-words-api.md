---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/tests/Api.UnitTests/TurnObjectiveWordsTests.cs
read: API/tests/Api.UnitTests/PlayTurnTests.cs, docs/wording.md
verify: cd API && test -f tests/Api.UnitTests/TurnObjectiveWordsTests.cs && dotnet build -warnaserror > ../.gemma/oc.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/oc.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/oc.log; exit 1; }
repeat: cd API && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*TurnObjectiveWordsTests"
---
The last step of the lesson `play-turn` asks who controls an objective, and "OC" is never explained. Mexican Spanish. "dice", never "die". Change no existing test.

In `End` of `PlayTurnLesson`:
1. The label of the three looks is "Objective Control (OC)" / "Control de Objetivos (OC)".
2. The text gets, after its first sentence: "Add the OC of the models on an objective. The higher total controls it." / "Suma el OC de las miniaturas que están en el objetivo. El total más alto lo controla."
3. The note of your two totals says how the number comes about, for example "5 models × 2" / "5 miniaturas × 2", followed by ", your total" / ", tu total". When the total is 0, only "your total" / "tu total".
4. The help of the question gets: "The higher total of OC controls it." / "El total de OC más alto lo controla."

Also, in `HitBack` of the same file, the row "Models you lose" has no `Applies`.

Tests, `TurnObjectiveWordsTests`, built like `PlayTurnTests`, over many seeds, in both languages: the label, the sentence of 2, that the numbers in the note multiply to the value shown, and that no table row of "They hit back" has `Applies`.
