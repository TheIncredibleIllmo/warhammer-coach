---
role: tester
level: 2
edit: e2e/tests/enemies.spec.ts, e2e/tests/words.ts, e2e/tests/layout.spec.ts
read: e2e/tests/library-pages.spec.ts, e2e/tests/abilities.spec.ts, UI/src/features/enemies/EnemyCard.tsx, UI/src/features/enemies/EnemyPage.tsx
verify: cd e2e && npx tsc --noEmit && UI_URL=http://localhost:5175 npx playwright test tests/enemies.spec.ts tests/layout.spec.ts
---
The app has new pages: `/enemies` (all enemy armies) and `/enemies/practice` (one army, one card for each enemy unit). Write one test that plays through them, in both languages. A copy of the app runs on http://localhost:5175 with the practice army. Never start, stop or change an app, and never press "Finish lesson".

1. `words.ts`: add what the test needs, English and Spanish. Copy the texts word for word from the block `enemies` in `UI/src/i18n/en.ts` and `es.ts`. The name of the army is `Practice opponent` / `Rival de práctica`.
2. `enemies.spec.ts`, one test `a player finds out who beats an enemy, and tries that attack`:
   - open `/units`, click the link "Know your enemy", click the link of the practice opponent
   - the text that says this army is invented is visible
   - the card (role `article`) `Harbor Crane` shows "Watch out" and "Most damage on average"
   - click the first "Try this attack" link in that card. Its accessible name starts with the same words and ends with the enemy, so find it with a regular expression
   - the lesson opens (`/lesson/`), and the region `Enemy Harbor Crane` (see `enemy` in the lesson texts of `UI/src/i18n` for the exact form in each language) is visible
   - reload the page: the region is still there
3. `layout.spec.ts`: add `/enemies` and `/enemies/practice` to `pages`.

Find elements by role and name. No waiting for a fixed time.
