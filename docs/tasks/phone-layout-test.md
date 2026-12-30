---
level: 2
edit: e2e/tests/layout.spec.ts
read: e2e/tests/lesson.spec.ts, e2e/tests/words.ts, e2e/playwright.config.ts
verify: cd e2e && npx biome check --write tests/layout.spec.ts && npm run -s check && npx playwright test tests/layout.spec.ts --reporter=list
---
Write a Playwright test that every page fits a phone, in both languages. The two projects of the config already run each test in English and in Spanish.

The app runs on http://localhost:5173 with the owner's real progress. Only open pages. Never click, answer a card or finish a lesson.

- Use a viewport of 390 x 844 for the whole file.
- Pages: `/`, `/practice`, `/train`, `/stratagems`, `/player`, and every lesson that the home page links to (read the paths from the links, as `lesson.spec.ts` does).
- On each page wait until its content is there, not only the loading line (`role="status"`), before you measure.
- Check that the page does not scroll sideways: `document.documentElement.scrollWidth` is not larger than `clientWidth`. Use `expect.poll`, or measure after the content is stable.
- Check that no button or link in `main` or in the navigation sticks out of the screen on the left or right.
- A failure must say which page it was and which element.
- One helper function at most, 3 parameters at most, no comments that repeat the code.
- If the app itself has a layout problem, leave the test failing and say so. Do not weaken the test.
