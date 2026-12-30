---
role: implementer
level: 2
edit: UI/src/features/home/HomePage.tsx, UI/src/app/app.test.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/features/home/LessonRow.tsx, UI/src/mocks/handlers.ts, UI/src/mocks/lessons.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts
verify: cd UI && npm run -s check && npx vitest run --project unit src/app && ! git diff --quiet -- src/features/home/HomePage.tsx && ! git diff --quiet -- src/app/app.test.tsx
---
A player who has finished every lesson and plays one again can leave it halfway. The big card at the top of the home page then only offers cards, so the player does not see where to go on.

The big card shows, in this order:

1. The first lesson that is halfway, done or not: "Step x of y" and the button "Continue lesson".
2. Else the next lesson that is not done, as today.
3. Else the text for "all lessons done" with the button for cards, as today.

- The line above the title must fit: a lesson that is halfway is not "Your next lesson". Add one short text for it to `home`, in both languages, words from `docs/spanish.md`.
- The mark "Next" in the list below stays on the first lesson that is not done.
- Write the tests in `app.test.tsx` first, and see them fail: every lesson done and one halfway; one lesson halfway while an earlier one is not done; nothing halfway. Change no other test.
- Keep the page as simple as it is: no new component, no new state.
