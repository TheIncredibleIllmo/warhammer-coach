---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/tests/Api.UnitTests/TurnSummaryWordsTests.cs
read: API/tests/Api.UnitTests/TurnObjectiveWordsTests.cs, docs/wording.md
verify: cd API && test -f tests/Api.UnitTests/TurnSummaryWordsTests.cs && dotnet build -warnaserror > ../.gemma/sum.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/sum.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/sum.log; exit 1; }
repeat: cd API && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*TurnSummaryWordsTests"
---
Beginners read some sentences of the lesson `play-turn` twice. Fix `PlayTurnLesson.cs`. Every text is `T("English", "Spanish")`, Mexican Spanish. "dice", never "die". Change no existing test; if one expects an old sentence, keep that sentence and report it.

1. The closing tip (`LastWords`) must follow from what happened:
   - Never "removed 0 models": say "your shots removed nobody" / "tus disparos no retiraron a nadie".
   - "the fight removed the rest" only when the shots removed at least 1; else "the fight removed all of them" / "el combate los retiró a todos" (1 enemy model: "the fight removed it" / "el combate la retiró").
   - "So only N could hit back" only when the shots or the fight removed fewer than all and N is smaller than the models at the start.
2. Singular: never "1 models" or "1 miniaturas", also in the table ("2 → 1 model").
3. The move step: "That keeps the charge open." becomes "This way you can still charge this turn."
4. The charge step: "The closest enemy model still stands, so X must cover N\"." becomes "To charge, X must reach the closest enemy model. It is N\" away."

Tests, `TurnSummaryWordsTests`, built like `TurnObjectiveWordsTests`, over many seeds, in both languages, one test for each of 1 to 4.
