---
role: tester
level: 2
edit: UI/src/features/home/LessonRow.stories.tsx, UI/src/features/training/SkillRow.stories.tsx, UI/src/features/training/Debrief.stories.tsx, UI/src/features/lessons/LessonDone.stories.tsx, UI/src/features/lessons/AttackPicker.stories.tsx
read: UI/src/features/stratagems/StratagemItem.stories.tsx, UI/src/features/lessons/LessonPlayer.stories.tsx, UI/.storybook/preview.tsx, UI/src/mocks/lessons.ts
verify: cd UI && npm run -s check && npx vitest run --project storybook src/features/home src/features/training src/features/lessons
---
Five components a player sees have no stories: `LessonRow`, `SkillRow`, `Debrief`, `LessonDone` and `AttackPicker`. Write one story file for each. Do not change a component.

- They use links, so they need a router. Look first how existing stories get one. If none does, write the smallest decorator inside the story files; do not add a package.
- One story for each state the component can show, no more. `LessonRow`: not started, next, halfway, done. `SkillRow`: never seen, cards due, some unseen, up to date. `Debrief`: some missed, none missed. `LessonDone`: the first time with a next lesson, and again with every lesson done. `AttackPicker`: as it opens.
- One story of each file is in Spanish, with a long name, because Spanish is longer and the rows are narrow.
- Every story has a `play` that checks the words that make this state different, as the player reads them. A state is never told by color alone, so there is always a word or a sign to look for.
- Use the data of the mocks. All names are invented: never a real unit or real rules text.
