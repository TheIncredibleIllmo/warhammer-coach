---
role: implementer
level: 2
edit: UI/src/api/schema.d.ts, UI/src/features/lessons/DiceTray.tsx, UI/src/features/lessons/DiceTray.stories.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/mocks/lessons.ts, UI/src/app/app.test.tsx, UI/.storybook/WithRouter.tsx, UI/src/features/home/LessonRow.stories.tsx, UI/src/features/training/SkillRow.stories.tsx, UI/src/features/training/Debrief.stories.tsx, UI/src/features/lessons/LessonDone.stories.tsx
read: UI/src/api/schema.d.ts, UI/src/features/lessons/LessonStep.tsx, UI/src/components/DieFace.tsx, docs/spanish.md
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features src/app && [ $(grep -rl "createMemoryHistory" src/features | wc -l) -eq 0 ]
---
Two things, in this order.

`UI/src/api/schema.d.ts` is already new and not committed: leave it as it is.

**1. Dice with nothing to reach.** `DiceRoll.target` can now be `null`: the dice only say how many attacks there are, or how much damage. Today `DiceTray` would write "2 + 4 = 6, and you need null or more".

- Without a target no die is marked, and there is no legend.
- `together` without a target shows only the sum, "2 + 4 = 6". One single die has no sum to show: leave that line out.
- With a target nothing changes.
- In `DiceTray.stories.tsx`: one story with several dice added up and no target, one with one die, and one with several dice that are not added up. Each has a `play` that checks what is there, and that no text says "you need" and no die says that it reached or missed.
- `Fire Spout` in `src/mocks/lessons.ts` is no longer "not yet": the API has a lesson for rolled attacks now. Rolled damage has none yet. Change the mock and the tests so they still show a weapon that has no lesson, with an invented weapon whose damage is rolled.

**2. One router for the stories.** Four story files each build the same router. Move it to `UI/.storybook/WithRouter.tsx` and use it in all four. `LessonDone.stories.tsx` needs a query client as well: keep that part there.
