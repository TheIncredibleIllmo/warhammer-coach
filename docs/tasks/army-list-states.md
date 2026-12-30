---
role: tester
level: 2
edit: UI/src/app/pages.stories.tsx, UI/src/app/app.test.tsx, UI/src/features/units
read: UI/src/mocks/handlers.ts, UI/src/mocks/data.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts, .agents/skills/ui-tests/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/app && grep -c "/list'" src/app/pages.stories.tsx | grep -qE "^([4-9]|[1-9][0-9])$"
---
The page `/list` works, but only its easy states are covered. Cover the others. Change the page only where a test shows a real fault, and say which.

**Stories** in `pages.stories.tsx`, so that `/list` has at least these four: the practice army; a pasted list that is in use; a pasted list with units we do not know (`inUse` false); the same in Spanish. The states come from mocks (`parameters.msw`), not from clicking.

**Tests** in `app.test.tsx`:
1. The list does not load: the message and "try again" appear, and trying again shows the page.
2. Saving fails without a `detail` (status 500): "not saved" appears, the typed text stays, and saving again works.
3. An empty text is refused without asking the API.
4. A refusal of the API disappears once the player saves a good text.
5. Two units with the same name are both shown.
6. After saving, the page `/units` shows what the API says now, not what it said before.
