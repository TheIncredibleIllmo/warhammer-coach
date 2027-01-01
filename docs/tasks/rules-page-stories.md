---
role: tester
level: 2
edit: UI/src/app/rules-pages.stories.tsx
read: UI/src/app/pages.stories.tsx, UI/src/app/app.test.tsx, UI/src/features/battlefield/BattlefieldPage.tsx, UI/src/features/units/DetachmentsPage.tsx, UI/src/mocks/battlefield.ts, UI/src/mocks/codex.ts, UI/src/mocks/handlers.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts
verify: cd UI && test -f src/app/rules-pages.stories.tsx && npx biome check src/app/rules-pages.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/app/rules-pages.stories.tsx
---
The pages `/battlefield` and `/detachments` have no stories. Write one new file, `rules-pages.stories.tsx`, in the form of `pages.stories.tsx`: the whole app, opened at a path, full screen. Change no other file.

Stories, each with one test of what the player sees:

- `Battlefield`: `/battlefield`. The heading of the page, and every mission of the mock as a heading.
- `BattlefieldSpanish`: the same page in Spanish. The heading of the page is the Spanish one.
- `BattlefieldEmpty`: the API answers with `noBattlefield`. The text that explains what is missing is shown.
- `BattlefieldOffline`: the request fails (`failing`). The message and the button to try again are shown.
- `Detachments`: `/detachments`. The heading of the page, and the names of the detachments of the mock.
- `DetachmentsSpanish`: the same page in Spanish. The heading is the Spanish one.
- `DetachmentsEmpty`: the API answers with `noCodex`. The text that explains what is missing is shown.

Rules:
- Take names from the mocks, never type them again. Take exact words from `en.ts` and `es.ts`.
- Find things by role and name. Wait with `findBy`, never for a fixed time. Do not test pictures: maps do not load in a story.
- A story sets its own language and handlers in `beforeEach`, like the others.
