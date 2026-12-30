---
role: implementer
level: 2
edit: UI/src/mocks/handlers.ts, UI/src/mocks/lessons.ts, UI/src/mocks/data.ts, UI/src/app/app.test.tsx
read: UI/src/features/units/PlanPage.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/units/UnitsPage.tsx
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features src/app
---
A finding from the review. The plan page links every job to `/units/$id`, but the mocks only know the guide of `iron-walker`. In `npm run dev:mock` and in the stories, every other link ends at an error.

Every unit id the mocks send must open: the jobs of both plans, the units of both lists, and the units of `/api/army`. An id nobody knows is still a 404.

- Give each of those units a small, true guide of its own name and kind: one weapon that fits its job is enough. Do not write seven long objects: one small function that builds a guide from a few values is better. `walkerGuide` stays as it is, because tests and stories read it.
- One test in `app.test.tsx` that goes through every id of the mock data, asks the mock for it, and gets the unit with the same name. Then a new unit in the mocks without a guide fails the test.
- All names and texts are invented, never a real unit.
