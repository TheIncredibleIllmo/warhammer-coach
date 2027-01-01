---
role: translator
level: 2
edit: API/src/Api/Features/Lessons/Content/UnitLesson.cs, API/src/Api/Features/Lessons/Content/SetupLesson.cs, API/src/Api/Features/Lessons/Content/TurnLesson.cs, API/src/Api/Features/Lessons/Content/CommandLesson.cs, API/src/Api/Features/Lessons/Content/MoveLesson.cs, API/src/Api/Features/Lessons/Content/ObjectiveLesson.cs, API/src/Api/Features/Lessons/Content/FirstTurnLesson.cs, API/src/Api/Features/Lessons/Lesson.cs
read: docs/wording.md, docs/spanish.md, API/src/Api/Features/Lessons/Scene.cs
verify: tools/wording.py API/src/Api/Features/Lessons/Content/UnitLesson.cs API/src/Api/Features/Lessons/Content/SetupLesson.cs API/src/Api/Features/Lessons/Content/TurnLesson.cs API/src/Api/Features/Lessons/Content/CommandLesson.cs API/src/Api/Features/Lessons/Content/MoveLesson.cs API/src/Api/Features/Lessons/Content/ObjectiveLesson.cs API/src/Api/Features/Lessons/Content/FirstTurnLesson.cs API/src/Api/Features/Lessons/Lesson.cs && cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
These lessons take a new player from the first look at a unit to the first turn.

Read `docs/wording.md` first: it is the specification. Then read **every** text of the files in `edit:`, aloud, as somebody who never played, and rewrite each one that is not clear at once. Many pass the checker and are still hard to read: they are the real work. Leave a text that is already easy.

Must not change:
- The rule itself: every number, condition, limit, "may" or "must", `{placeholder}`, section number, key and id. If you think a rule is wrong, leave it and say so at the end.
- Code outside the texts, the order of answers, and the number of steps, rows and dice.
- Both languages say the same. The Spanish is Mexican Spanish, written fresh, not word for word.
- An answer option has at most 40 characters. Titles stay short.
- Names printed in the English books, and the letters such as BS or AP.

For these files:
- A lesson talks like a friend at the table: read, look, decide, roll, see what it means. A tip says why it helps.
- A `Help` text says how to find the answer, never the answer itself.
- In `Lesson.cs` keep every lesson title and "This lesson does not exist." with its Spanish: tests use them.
At the end, list up to ten of your changes as before and after, and every text you were not sure about.
