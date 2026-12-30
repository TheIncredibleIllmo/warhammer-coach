---
role: implementer
level: 2
edit: UI/src/api/client.ts, UI/src/api/queries.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/mocks/handlers.ts, UI/src/mocks/data.ts, UI/src/features/units, UI/src/routes/plan.tsx, UI/src/routeTree.gen.ts, UI/src/app/app.test.tsx, UI/src/app/pages.stories.tsx
read: UI/src/api/schema.d.ts, API/src/Api/Features/Armies/GetPlan.cs, UI/src/features/units/ListPage.tsx, docs/spanish.md, .agents/skills/ui-design/SKILL.md, .agents/skills/ui-feature/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features/units src/app && grep -q '"/plan"' src/features/units/UnitsPage.tsx && grep -q "army/plan" src/mocks/handlers.ts
---
A new page `/plan`: how to play the player's list. The types are in `schema.d.ts` (`getPlan` on `/api/army/plan`). The API is being built at the same time, so work with mocks. The API sends all advice as finished text in the player's language: show it, never write your own.

**Page**, from top to bottom:
1. Title "How to play your list", the name of the list, one sentence: each unit has one main job. When `isYours` is false, say that this is the practice army and link to `/list`.
2. "What each unit is for": one card for each job, in the order of the API. The name of the job in words with a small own icon in the style of the icons we have (lead, carry, hunt, hold, fight, shoot), then the unit's name as a link to `/units/$id`, then `do` as the main text and `why` below it, quieter. Two units may have the same name and id: both are shown, with stable keys.
3. "Is your list ready?": one entry for each check. The question, then "Ready" or "Watch out" as a word with a sign, never by color alone and never red against green, then the answer, then the units that help.

Loading and failing look like on `ListPage`. `UnitsPage` gets a link "How to play this list" beside the link that changes the list; it is the more important of the two. Saving or forgetting a list on `/list` must fetch the plan again too.

**Texts** in both languages. **Mocks**: one job of each kind and four checks, two covered and two not, with invented names. **Tests** in `app.test.tsx`: from the units page to the plan and on to a unit; loading fails and trying again works; a new list brings a new plan. **Stories** in `pages.stories.tsx`: the page in English and Spanish.
