---
role: tester
level: 2
edit: e2e/tests/counter.spec.ts, e2e/tests/words.ts
read: e2e/tests/lesson.spec.ts, e2e/tests/enemies.spec.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts, docs/decisions/play-turn.md
verify: cd e2e && test -f tests/counter.spec.ts && npx biome check . && npx tsc --noEmit && UI_URL=http://localhost:5175 npx playwright test tests/counter.spec.ts
---
Two new things in the app have no test in a real browser. Write one new file, `counter.spec.ts`, with two tests, in both languages like the others. A copy of the app runs on http://localhost:5175 with the practice army. Never start, stop or change an app.

1. `words.ts`: add what the tests need, English and Spanish, word for word from `UI/src/i18n/en.ts` and `es.ts`.
2. Test `the step counter does not tell how the charge ends`:
   - before and after the test, delete the saved place of `play-turn` (204 or 404), as `enemies.spec.ts` does
   - open `/lesson/play-turn`. Step 1 says "Step 1 of at most 13" / "Paso 1 de 13 como máximo"
   - play to the last step: answer, roll, next, as in `play` of `lesson.spec.ts`. On every step before the last the counter says "at most 13"
   - on the last step, where the button to finish shows, the counter has no "at most", and both its numbers are the same
   - do not press "Finish lesson"
3. Test `a unit that is not in the army leads back to the list`:
   - open `/units/nobody`: the text is shown, and there is no button to try again
   - click the link back: the page is `/units`, and `Iron Walker` is there

Find elements by role and name. No waiting for a fixed time. The dice differ on every run, so nothing may depend on how the turn goes.
