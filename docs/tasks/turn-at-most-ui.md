---
role: implementer
level: 2
edit: UI/src/api/schema.d.ts, UI/src/features/lessons/LessonPlayer.tsx, UI/src/features/home/LessonRow.tsx, UI/src/features/home/HomePage.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/app/at-most.test.tsx
read: UI/src/app/enemies.test.tsx, UI/src/mocks/lessons.ts, UI/src/mocks/handlers.ts, UI/src/components/ProgressBar.tsx, docs/decisions/play-turn.md
verify: cd UI && test -f src/app/at-most.test.tsx && npm run -s api:check && npx biome check src && npx tsc --noEmit && npx vitest run --project unit
repeat: cd UI && npx vitest run --project unit src/app/at-most.test.tsx
---
In the lesson `play-turn` the dice decide how many steps there are. "Step 7 of 9" tells the player that the charge fails, before they roll. The API now sends `atMost`: the most steps the lesson can have, or null for every other lesson. It is in the lesson itself and in `halfway` of the lesson list.

First run `npm run api:types` in `UI/`. It writes `schema.d.ts` from the API beside it. Do not edit that file by hand.

One new text, `lesson.stepAtMost(step, most)`:
- English: `Step 3 of at most 13`
- Spanish: `Paso 3 de 13 como máximo`

- `LessonPlayer`: with `atMost`, every step but the last shows the new text, and the progress bar counts up to `atMost`. The last step shows the real number as today ("Step 9 of 9") and a full bar. Without `atMost` nothing changes.
- `LessonRow` and `HomePage`: a halfway lesson with `atMost` shows the new text. Without it nothing changes.

New file `at-most.test.tsx`, built like `enemies.test.tsx`, with a small lesson of its own made from `turnLesson`, three steps without questions or dice and `atMost: 13`:
1. The first step says "Step 1 of at most 13", and "of 3" is nowhere on the page. The progress bar has 13 as its highest value.
2. The last step says "Step 3 of 3", and the bar is full.
3. A halfway lesson on the home page with `{ step: 2, steps: 3, atMost: 13 }` says "Step 2 of at most 13", and "of 3" is nowhere.
4. A lesson with `atMost: null` says "Step 1 of 3".
5. In Spanish the first step says "Paso 1 de 13 como máximo".

If TypeScript asks for `atMost` in an existing mock or story, tell so in your hand-over note and stop.
