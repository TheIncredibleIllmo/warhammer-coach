---
role: translator
level: 2
edit: API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Lessons/Say.cs, API/src/Api/Features/Lessons/Scene.cs, API/src/Api/Features/Lessons/Content/CombatLessons.cs, API/src/Api/Features/Lessons/Content/StratagemLesson.cs
read: docs/wording.md, docs/spanish.md, API/src/Api/Features/Lessons/Lesson.cs
verify: tools/wording.py API/src/Api/Features/Lessons/AttackSteps.cs API/src/Api/Features/Lessons/Say.cs API/src/Api/Features/Lessons/Scene.cs API/src/Api/Features/Lessons/Content/CombatLessons.cs API/src/Api/Features/Lessons/Content/StratagemLesson.cs && cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
The lessons on shooting, charging, fighting and stratagems lead a new player through one attack, one roll at a time.

Read `docs/wording.md` first: it is the specification. Then read **every** text of the files in `edit:`, aloud, as somebody who never played, and rewrite each one that is not clear at once. Many pass the checker and are still hard to read: they are the real work. Leave a text that is already easy.

Must not change:
- The rule itself: every number, condition, limit, "may" or "must", `{placeholder}`, section number, key and id. If you think a rule is wrong, leave it and say so at the end.
- Code outside the texts, the order of answers, and the number of steps, rows and dice.
- Both languages say the same. The Spanish is Mexican Spanish, written fresh, not word for word.
- An answer option has at most 40 characters. Titles stay short.
- Names printed in the English books, and the letters such as BS or AP.

For these files:
- Say who rolls, how many dice, and what result they need. Then say what it means.
- Keep word for word, because tests use them: every `Title`, "Roll 1 of 3" and the like, "How many attacks?", "¿Cuántos ataques?", "How much damage?", "The whole attack", "no wound", "Nobody", "They hit back", "Nobody hits back", "May this unit shoot?", "mortal wound", "herida mortal", "Command Re-roll"; a roll's result still starts with the number of attacks and the word "attack".
At the end, list up to ten of your changes as before and after, and every text you were not sure about.
