---
role: tester
level: 2
edit: API/tests/Api.UnitTests/WeaponLessonTests.cs
read: API/tests/Api.UnitTests/LanguageTests.cs, API/tests/Api.UnitTests/CriticalTests.cs, API/tests/Api.UnitTests/LessonTests.cs, API/tests/Api.UnitTests/Helpers.cs, API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Lessons/Attack.cs, API/src/Api/Features/Lessons/Step.cs, docs/spanish.md
verify: cd API && dotnet build > ../.gemma/wl.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build >> ../.gemma/wl.log 2>&1 && git diff --quiet -- src openapi || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/wl.log; exit 1; }
---
The attack lesson builds its sentences from many parts: rolled attacks, rolled damage, Sustained Hits, Twin-linked, Lethal Hits, Devastating Wounds, Torrent, and a target without a save. Each part has tests, their combinations do not. Write them in one new file, `WeaponLessonTests.cs`.

Go through all sensible combinations of these, each with at least 50 fixed seeds, in English and in Spanish. Leave out Lethal Hits together with Devastating Wounds: it has no lesson. Check for every step of `AttackSteps.For`:

1. A step with a question has the answer among its options, and has help.
2. A step without a question and without a roll still tells the player something in its text or tip.
3. No text has two spaces in a row, a space before a full stop, two full stops in a row, or an empty part.
4. The number of dice in each roll fits: to hit = the attacks, to wound = hits without the Lethal ones, to save = wounds without the Devastating ones.
5. Singular and plural fit in both languages: never "1 hits", "1 wounds", "1 heridas", "1 impactos", "1 attacks", "1 ataques".
6. In Spanish no plain English word is left. Names of abilities and units stay English: see how `LanguageTests` does it.

When a test finds a real fault in the app, do not change the app and do not weaken the test. Mark that one case with `Skip` and a reason that says which text is wrong, and name it in your answer. Claude Code fixes it.
