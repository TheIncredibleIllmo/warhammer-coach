---
role: implementer
level: 2
at: API=881903b, UI=a08a393, extractor=3f9261c
edit: UI/src/features/lessons/LessonStep.tsx, UI/src/features/lessons/LookList.tsx, UI/src/features/lessons/RowTable.tsx
read: UI/src/features/lessons/LessonStep.tsx, UI/src/features/lessons/LessonStep.stories.tsx
verify: cd UI && test -f src/features/lessons/LookList.tsx && test -f src/features/lessons/RowTable.tsx && ! grep -qE "function (LookList|RowTable)" src/features/lessons/LessonStep.tsx && npm run -s check && npx vitest run --project storybook src/features/lessons/LessonStep.stories.tsx src/features/lessons/LessonPlayer.stories.tsx
---
`LessonStep.tsx` holds three components. Move `LookList` and `RowTable` into files of their own in the same folder, with a named export and the comment that belongs to them.

What the player sees does not change: same elements, same classes, same texts. `LessonStep.tsx` keeps only the imports it still needs. The stories exist and must pass unchanged.
