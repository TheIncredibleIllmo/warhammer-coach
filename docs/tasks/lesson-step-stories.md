---
role: tester
level: 2
edit: UI/src/features/lessons/LessonStep.stories.tsx
read: UI/src/features/lessons/LessonStep.tsx, UI/src/features/lessons/LessonPlayer.stories.tsx, UI/src/mocks/lessons.ts, .agents/skills/ui-tests/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project storybook src/features/lessons/LessonStep.stories.tsx && [ $(grep -c "\.test(" src/features/lessons/LessonStep.stories.tsx) -ge 5 ]
---
`LessonStep` is the heart of a lesson and the only part of a feature without stories of its own. Create `UI/src/features/lessons/LessonStep.stories.tsx`. The component does not change.

Use the first step of `shootLesson` (it has a question, help, a table and a roll) and change it with a spread where a story needs something else. Invent short texts, never real rules text.

Stories, each with at least one test on what the player sees or can do:

1. **Asking**: nothing picked. The help can be opened, no row is marked, there is no button to roll. Picking an answer calls `onPick` with it.
2. **Right**: the right answer is picked. "Right." and the reason are there, the row that counts is marked "this one", the button to roll is there and calls `onRoll`.
3. **Wrong**: another answer is picked. "Not quite." and the reason are there, and the row that counts is marked too.
4. **Rolled**: picked and rolled. The result of the dice is there, the button is gone, and the tip shows only now (give the step a tip).
5. **ForTheOpponent**, in Spanish: `roll.yours` is false. The button has the Spanish text for the opponent's roll, taken from `src/i18n/es.ts`.
6. **OnlyText**: a step with only a title, a text and a rule. No list, no table, no question, and the title has the focus.

- Find things by role and name. The story in Spanish sets the language with `usePreferences`, as `AttackPicker.stories.tsx` does.
- At least 5 tests in the form `Story.test(...)`.
