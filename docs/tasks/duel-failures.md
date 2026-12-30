---
edit: UI/src/app/app.test.tsx, UI/src/app/App.stories.tsx
read: UI/src/features/duel/DuelPage.tsx, UI/src/mocks/handlers.ts
verify: cd UI && npm run -s check && npm test
---
The duel page has two failure states that nothing tests. Add the tests; do not change the page. Use the `ui-tests` skill.

In `app.test.tsx`, two integration tests:
- The duel does not load: the message "The duel did not load. Check that the API is running." is shown. When the API is back and the player presses the retry button, the title "How many wounds get through?" appears.
- The roll fails: after choosing a guess of 2 and pressing "Roll the dice", the message "The dice did not roll. Try again." is shown and the guess is still 2. When the API is back and the player retries, "3 got through. The average is 1.7." appears.

In `App.stories.tsx`, one story `DuelOffline`, built like `HomeOffline`.
