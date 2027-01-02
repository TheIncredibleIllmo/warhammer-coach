---
role: implementer
level: 2
tool: codex
edit: UI/src/features/units/WeaponCard.tsx, UI/src/features/units/WeaponCard.stories.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/units/TargetGuide.tsx, UI/src/features/units/TargetGuide.stories.tsx, UI/src/features/units/AbilityExample.tsx, UI/src/styles.css
read: UI/src/app/app.test.tsx, UI/src/mocks/lessons.ts, UI/src/i18n/en.ts, UI/src/app/preferences.ts
verify: cd UI && npm run -s check && npm run -s test:unit && npx vitest run --project storybook src/features src/app src/components
---
A unit page is 12 phone screens long, because every weapon repeats the same targets and notes. The tests in `app.test.tsx` are the specification. All texts exist in `units`; add none.

1. **`TargetGuide({ targets })`**, new: one `<details>` with `texts.targets` as summary. Inside, for each target its name in bold and its `facts`, then `texts.usually`. `UnitPage` shows it once, above the weapons, with the `against` of the first weapon that has any. Not shown when there is none.
2. **`WeaponCard`**: take out `facts` and `usually`. Make the strength word bright, not soft. One line per target: name and strength word, under it the result in bold.
3. **A weapon with several modes:** under `pickMode`, a list with one line per target: `texts.useMode(target, mode)`, with the mode whose `share` is the largest for that target. Leave a target out when every mode has the strength `None`, or when two modes share the largest number. Inside such a card no target gets `best`.
4. The tiles with the weapon's numbers: three columns below 640 px, one row from there. Nothing stands alone in a row of its own.
5. **Swaps in `UnitPage`:** in Spanish (`usePreferences`), `texts.swapsEnglish` in small soft text under the heading.
6. **`AbilityExample`**: no border. The raised background is enough.
7. **`styles.css`**, base layer: every `summary` is at least 44 px high (`min-height: 2.75rem`, `padding-block: 0.625rem`), so that a finger hits it. Keep the cursor rule.

Stories: the guide in both languages, a weapon with two modes where one wins, and one with a tie.
