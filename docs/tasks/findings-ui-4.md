---
role: implementer
level: 2
edit: UI/src/features/lessons/LessonPage.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/units/WeaponCard.tsx, UI/src/features/units/WeaponCard.stories.tsx, UI/src/app/app.test.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/components/RuleRef.tsx, UI/src/mocks/handlers.ts, UI/src/mocks/lessons.ts, docs/spanish.md
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features src/app && grep -q "resetFailed" src/i18n/en.ts && grep -q "resetFailed" src/i18n/es.ts && grep -q "RuleRef" src/features/units/WeaponCard.tsx && grep -q "RuleRef" src/features/units/UnitPage.tsx
---
Three findings from the review of our pull request. Fix each one, with a test that fails without the fix.

1. `LessonPage`: when starting a lesson over fails, the player is told nothing. Show a `Notice` with a new text `lesson.resetFailed` in both languages, for example "The lesson was not reset. Try again." The button stays, so pressing it again is the retry; the notice goes away once it works. Test in `app.test.tsx`: the DELETE of the place fails, the notice appears, and the step is still the same.
2. `UnitPage`: a core ability comes with the section of the rules (`item.rule`), but the page does not offer it. Show `RuleRef` under the explanation when `rule` is there. When it is null, show nothing.
3. `WeaponCard`: the same for the keywords of a weapon (`keyword.rule`). Test in `WeaponCard.stories.tsx`: opening the section of a keyword shows a paragraph of the mock rule. Use the mock that is there.

`RuleRef` is small and grey already: do not restyle it, and do not change it.
