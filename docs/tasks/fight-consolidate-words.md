---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/CombatLessons.cs, API/tests/Api.UnitTests/FightLessonTests.cs
read: API/tests/Api.UnitTests/LessonTests.cs, API/tests/Api.UnitTests/Helpers.cs, API/src/Api/Features/Lessons/GetLesson.cs
verify: cd API && test -f tests/Api.UnitTests/FightLessonTests.cs && dotnet build -warnaserror > ../.gemma/consolidate.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*FightLessonTests" --filter-class "*LessonTests" --filter-class "*LanguageTests" --filter-class "*PlaceTests" >> ../.gemma/consolidate.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/consolidate.log; exit 1; }
repeat: cd API && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*FightLessonTests"
---
The lesson `fight` ends with the step "Consolidate". Its question always says "The enemy is gone", also right after the step "They hit back", where enemy models are still standing. The player just saw them.

In `FightLesson.Steps`, the step before it already knows whether every enemy model was removed (`steps.Any(s => s.Fallen == target.Models)`). Work that out once, and use it for both steps.

- Every enemy model removed: the question stays exactly as it is.
- Enemy models left, the question becomes:
  - English: `In another fight, the enemy is gone and an objective is 2" away. What do you do?`
  - Spanish: `En otro combate, el enemigo ya no está y hay un objetivo a 2". ¿Qué haces?`
- The title, text, options, right answer, reason, help and tip of the step do not change. The number of steps does not change, and no extra dice are rolled.

Write `FightLessonTests.cs`, built like the seeded tests in `LessonTests.cs`: 200 seeds of the lesson `fight`.
1. When a step is called "They hit back", the question of the last step starts with "In another fight".
2. When a step is called "Nobody hits back", it starts with "The enemy is gone".
3. Both ways happen at least once in these seeds.
4. In Spanish (`Helpers.In`) the same two starts: "En otro combate" and "El enemigo ya no está".

Change no other test.
