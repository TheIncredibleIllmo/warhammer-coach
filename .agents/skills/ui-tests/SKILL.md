---
name: ui-tests
description: "Write or fix UI tests: Vitest unit, MSW integration, Storybook and Playwright. Use when adding or repairing tests in UI/."
---

# UI tests

| Test | Use it for | Pattern | Run |
| :--- | :--- | :--- | :--- |
| Unit | Reducers, schemas, pure functions | `drillSlice.test.ts` | `npm run test:unit` |
| Integration | A flow across pages, API mocked by MSW | `src/app/app.test.tsx` | `npm run test:unit` |
| Story | One component or page state, in a real browser, with accessibility checks | `AnswerOption.stories.tsx` | `npm run test:stories` |
| End to end | The real API and database, few and important | `e2e/tests/lesson.spec.ts`, its own repo | `tools/stack.sh e2e` from the root |

- Find elements by role and name, as a player would. No test ids and no class names.
- Change a response for one test with `server.use(failing('/api/...'))`, or `msw.use(...)` in a story's `beforeEach`.
- An unmocked request fails the test. Add the handler; do not silence it.
- Preferences, the language included, are reset after each test. End to end runs in both; its words are in `e2e/tests/words.ts`.
- Test behavior, not implementation. No snapshots.
- End-to-end tests use a throwaway database, never the player's progress.
