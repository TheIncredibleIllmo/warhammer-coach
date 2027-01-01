---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/src/Api/Features/Lessons/Content/TurnStrip.cs
read: API/src/Api/Features/Lessons/Strip.cs, API/src/Api/Features/Lessons/Step.cs, API/src/Api/Features/Lessons/Turn.cs, API/tests/Api.UnitTests/StripBeforeTests.cs, API/tests/Api.UnitTests/StripTests.cs
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --no-build --filter-class Api.UnitTests.StripBeforeTests && dotnet test --project tests/Api.UnitTests --no-build --filter-class Api.UnitTests.StripTests --filter-not-method "*measured_line*"
---
The lesson `play-turn` draws a table strip on each step. Until the player has answered and rolled, the app shows the strip of the step before, so the measured line is the wrong one: before the shot it still shows the distance of the other unit.

`Step.StripBefore` is new and ready in `Step.cs`. Fill it in `PlayTurnLesson`, for every step that has a question or a roll, and only for those.

It holds the places at the end of the step before (`From` is null everywhere, a fallen enemy stays `Gone`) and measures what this step is about:

| Step | Line |
| :--- | :--- |
| Take your objective | Holder to near objective |
| Move up | Fighter to enemy, before the move |
| The first roll of the shooting | Holder to enemy |
| The charge odds, and the charge roll | Fighter to enemy |
| Every other step | No line |

One more change: when the charge fails, `Strip` of the step "Roll the charge" keeps the line from fighter to enemy. When it works, there is no line.

Keep it simple: one helper in `TurnStrip` that measures between any two marks is enough. `MeasureToEnemy` may become part of it. At most 3 parameters for each function.

Change no text and no test. Tests in `TurnNumbersTests` and the two about "How likely is the charge?" fail now and belong to the next task.
