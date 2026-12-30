---
role: implementer
level: 2
edit: UI/src/components/TableSketch.tsx, UI/src/components/TableSketch.stories.tsx, UI/src/features/units/PlanPage.tsx, UI/src/app/app.test.tsx, UI/src/mocks/lessons.ts, UI/src/mocks/data.ts, UI/src/features/lessons/AttackPicker.stories.tsx
read: UI/src/features/lessons/LessonStep.tsx, UI/src/api/schema.d.ts, UI/src/i18n/en.ts
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features src/app src/components
---
The API is merged before the UI. In between, it may already send a value this UI does not know. Today one new drawing breaks the whole lesson page, because `texts[picture].label` reads from nothing.

1. `TableSketch` shows nothing for a drawing it does not know. The lesson step around it stays complete: its title, text, question and buttons. No empty box is left either.
2. `PlanPage` does the same for a job it does not know: the unit, what to do and why are shown, only the label with its icon is left out.
3. One app test for each: the mock sends a value that does not exist (a cast in the test is fine), and the player still sees the rest and can go on. Without the fix both tests fail.
4. The API has a lesson for rolled damage now. The mock weapon `Heat Beam` says "Its damage is rolled, which has no lesson yet." Let it use an ability instead, the way the API writes it: "It uses [MELTA 2], which has no lesson yet."

Do not add a general mechanism for unknown values. Two small checks are enough.
