---
role: tester
level: 2
edit: UI/src/app/enemies.stories.tsx
read: UI/src/app/pages.stories.tsx, UI/src/app/enemies.test.tsx, UI/src/features/enemies/EnemiesPage.tsx, UI/src/features/enemies/EnemyPage.tsx, UI/src/mocks/opponents.ts, UI/src/mocks/handlers.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts
verify: cd UI && test -f src/app/enemies.stories.tsx && npx biome check src/app/enemies.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/app/enemies.stories.tsx
---
The two pages about enemy armies, `/enemies` and `/enemies/$id`, have no stories. Write one new file, `enemies.stories.tsx`, in the form of `pages.stories.tsx`: the whole app, opened at a path, full screen. Change no other file.

Stories, each with one test of what the player sees:

- `Enemies`: `/enemies`. Every army of the mock is a link, and each link shows how many units it has.
- `EnemiesSpanish`: the same page in Spanish. The heading is the Spanish one.
- `EnemiesOffline`: the list fails (`failing`). The message and the button to try again are shown.
- `Enemy`: `/enemies/dockers`. The heading is the name of the army, and there is one `article` for each of its units.
- `EnemySpanish`: the same page in Spanish. The link back to the list is in Spanish.
- `EnemyUnknown`: `/enemies/nobody`. The message about an unknown army and the link back to the list are shown, and there is no button to try again.

Rules:
- Take numbers and names from the mock (`opponents`, `opponent`), never type them again. Take exact words from `en.ts` and `es.ts`.
- Find things by role and name. Wait with `findBy`, never for a fixed time.
- A story sets its own language and handlers in `beforeEach`, like the others, so the order of the stories does not matter.
