---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Scene.cs, API/src/Api/Features/Lessons/GetLesson.cs, API/src/Api/Features/Lessons/Attack.cs
read: API/src/Api/Features/Opponents/Opponent.cs, API/src/Api/Features/Lessons/Lesson.cs, API/tests/Api.UnitTests/EnemyTargetTests.cs, API/tests/Api.UnitTests/LessonTests.cs
verify: cd API && dotnet build > ../.gemma/target.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*EnemyTargetTests" --filter-class "*LessonTests" --filter-class "*CriticalTests" --filter-class "*Rolled*" --filter-class "*PlaceTests" --filter-class "*ArchitectureTests" >> ../.gemma/target.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/target.log; exit 1; }
---
In the lessons `shoot` and `fight`, the player can already choose a unit of their own army as the target. Now `target` may also name a unit of an enemy army: `practice:tide-crew`, which is `Opponent.TargetId(unit)`. `Scene.Opponents` is already filled by the handlers.

- `Scene.Choose`: look for the target in the player's army first, then in `Opponents`. A wrong name stays the same "not found" error. Only the target may be an enemy, never the attacking unit.
- The attack remembers the id the target was asked for by, because a unit does not know its army. `Choice.Target` and the id of the second unit in `Cast` must be that id, so a saved place finds the enemy again. Everywhere else a unit's own id stays.
- Without a wanted target nothing changes: the same unit, the same dice.

The tests are in `EnemyTargetTests.cs`. Do not change them. At most 3 parameters per function.
