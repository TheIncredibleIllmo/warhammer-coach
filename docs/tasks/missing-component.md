---
role: implementer
level: 2
edit: UI/src/components/Missing.tsx, UI/src/components/Missing.stories.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/lessons/LessonPage.tsx, UI/src/features/enemies/EnemyPage.tsx
read: UI/src/components/Notice.tsx, UI/src/components/Notice.stories.tsx, UI/src/features/home/LessonRow.stories.tsx, UI/src/app/unknown.test.tsx
verify: cd UI && test -f src/components/Missing.tsx && test -f src/components/Missing.stories.tsx && test $(grep -l "<Missing" src/features/units/UnitPage.tsx src/features/lessons/LessonPage.tsx src/features/enemies/EnemyPage.tsx | wc -l) -eq 3 && npx biome check src && npx tsc --noEmit && npx vitest run --project unit src/app/unknown.test.tsx src/app/enemies.test.tsx && npx vitest run --project storybook src/components/Missing.stories.tsx
---
Three pages show the same block when the API does not know an address: a `Notice` without a button, and below it a link back. Make it one component. The player sees no difference.

- `Missing.tsx`: `Missing({ message, to, back })`. `message` is the text, `to` is where the link goes, `back` is its text. Same elements and classes as now. `to` only allows `'/'`, `'/units'` and `'/enemies'`.
- `UnitPage`, `LessonPage` and `EnemyPage` use it for the address that is not there. Nothing else in them changes, also not the link at the top of a page that did load.
- `Missing.stories.tsx`, in the form of `LessonRow.stories.tsx`, because a link needs the router. One story with a test: the message is shown, the link has the right address, and there is no button.

Change no test and no text.
