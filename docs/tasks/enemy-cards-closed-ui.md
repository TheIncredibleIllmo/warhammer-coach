---
role: implementer
level: 2
edit: UI/src/features/enemies/EnemyCard.tsx, UI/src/features/enemies/EnemyCard.stories.tsx, UI/src/app/enemies.test.tsx, UI/src/app/enemies.stories.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/features/enemies/EnemyPage.tsx, UI/src/components/HelpBox.tsx, .agents/skills/ui-design/SKILL.md, docs/spanish.md
verify: cd UI && grep -q "<details" src/features/enemies/EnemyCard.tsx && grep -q "Practice with one weapon" src/i18n/en.ts && grep -q "Your best answer" src/i18n/en.ts && npm run -s check && npx vitest run src/app/enemies.test.tsx src/i18n && npx vitest run --project storybook src/features/enemies src/app/enemies.stories.tsx
---
An enemy page is thousands of pixels long and every unit is open. A beginner gets lost. Each enemy unit starts closed and shows only what helps to choose.

1. `EnemyCard` becomes a `<details>` with the same border and background, closed at first. The `summary` holds the drawing, the name (still the `h2`, still the name of the article), the facts line, and one new line with the best answer: "Your best answer: Infernus Squad" from `answers[0].name`. Without answers the line says what `texts.nobody` says now in short: "Nobody in your army hurts it much".
2. Opened, it shows all that it shows today, in the same order: watch out, the answers, the folded numbers.
3. The whole summary is the touch target, at least 44 px high, with a visible mark that it opens (the browser's own triangle is fine). Focus stays visible.
4. The link that says "Try it with Heavy Flamer" stands under a number that counts all guns of the unit. Change the text of `tryIt` to "Practice with one weapon: Heavy Flamer", and in Spanish "Practica con un arma: Heavy Flamer". `tryWith` stays as it is.
5. New texts in `en.ts` and `es.ts`, short, "you" and "tú".
6. Tests: closed at first and the best answer is readable; a click opens it; an enemy without answers. Existing tests open the card first where they need its content. Do not weaken what they check.

Change nothing outside these files. I look at the page at 390 and 1280 px.
