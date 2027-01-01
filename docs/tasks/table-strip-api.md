---
role: implementer
level: 2
edit: API/src/Api/Features/Lessons/Content/PlayTurnLesson.cs, API/src/Api/Features/Lessons/Content/TurnStrip.cs
read: API/src/Api/Features/Lessons/Strip.cs, API/src/Api/Features/Lessons/Turn.cs, API/src/Api/Features/Lessons/Step.cs, API/tests/Api.UnitTests/StripTests.cs, docs/decisions/table-strip.md
verify: cd API && dotnet build -warnaserror 2>&1 | tail -3 && dotnet test --project tests/Api.UnitTests --no-build
---
Every step of the lesson `play-turn` gets a `Strip`: where everybody stands at the end of that step, in inches on one line. The types are ready in `Strip.cs`. Change no type, no text and no test.

Put the places into a new static class `TurnStrip` in `TurnStrip.cs`, and let `PlayTurnLesson` add a strip to each step it yields.

Places, in inches from left to right:
- The enemy stands at E, the middle objective at E + 2.
- The near objective is `turn.Shooting.Attack.Weapon.Range * 3 / 4` left of the enemy. The holder starts `turn.Walk` left of it.
- The fighter starts `turn.Gap` left of the enemy.
- Move everything so that the mark that is farthest left at the start stands at 2. `Length` is the middle objective + 2. It is the same on every step.

Who moved, as `From` on that step only: the holder to the near objective in "Take your objective"; the fighter by its Move in "Move up"; the fighter to the enemy in "Roll the charge" when `turn.Charged`; the fighter onto the middle objective in "Nobody hits back". After that they stay there.

`Gone` on the enemy: from the step on where `Fallen` is all its models.

`Measure`, when both stand still on the table and the enemy is not gone: fighter to enemy on "The table", "Move up" and "Is it worth the risk?"; holder to enemy on the first step of the shooting. Nothing on the other steps.

Names: both units and the enemy by their `Name`; the objectives "Near objective" / "Objetivo cercano" and "Middle objective" / "Objetivo del centro".

Work with the step titles nowhere: they change with the language. Give each step its strip where it is made.
