---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Lesson.cs, API/src/Api/Features/Lessons/GetLesson.cs, API/src/Api/Features/Lessons/ListLessons.cs, API/openapi/Api.json, API/tests/Api.UnitTests/AtMostTests.cs, API/tests/Api.IntegrationTests/AtMostTests.cs
read: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/tests/Api.UnitTests/PlayTurnTests.cs, API/tests/Api.IntegrationTests/PlaceTests.cs, docs/decisions/play-turn.md
verify: cd API && test -f tests/Api.UnitTests/AtMostTests.cs && test -f tests/Api.IntegrationTests/AtMostTests.cs && dotnet build -warnaserror > ../.gemma/atmost.log 2>&1 && grep -q atMost openapi/Api.json && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/atmost.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build --filter-class "*AtMostTests" --filter-class "*PlaceTests" >> ../.gemma/atmost.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/atmost.log; exit 1; }
repeat: cd API && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*AtMostTests"
---
The lesson `play-turn` has fewer steps when the charge fails. The app shows "Step 3 of 9", and that gives the failed charge away before the player rolls. The app needs a number that gives nothing away.

- `Lesson` gets `public int? AtMost { get; init; }`, with a short summary: the most steps it can have, when the dice decide how many. Set it to 13 for `play-turn`. Every other lesson leaves it empty.
- `GetLesson.Response` gets `public int? AtMost { get; init; }`, filled from the lesson.
- `ListLessons.Halfway` gets `public int? AtMost { get; init; }`, filled from the lesson. Its `Step` and `Steps` stay as they are.
- `Steps`, the dice and the saved places do not change. `openapi/Api.json` is written by the build.

Unit tests, `AtMostTests`, with the practice army and `PracticeOpponent.Opponent`, like `PlayTurnTests`:
1. Over 400 seeds, no `play-turn` has more steps than `AtMost`, and at least one has exactly that many. So the number is neither too low nor too high.
2. Of all lessons of the practice army, only `play-turn` has it.

Integration test, `AtMostTests`, like `PlaceTests`: save a place at the second step of `play-turn`. Then `GET /api/lessons/play-turn` says `atMost` 13, and its entry in `GET /api/lessons` has `halfway.atMost` 13. A lesson such as `move` has `atMost` null. Delete the place at the end.
