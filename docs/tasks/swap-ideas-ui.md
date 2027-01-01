---
role: implementer
level: 2
edit: UI/src/features/units/SwapIdeas.tsx, UI/src/features/units/ListPage.tsx
read: UI/src/features/units/SwapIdeas.stories.tsx, UI/src/app/swaps.test.tsx, UI/src/features/units/PlanPage.tsx, UI/src/features/units/WeaponCard.tsx, UI/src/i18n/en.ts, UI/src/mocks/data.ts, .agents/skills/ui-design/SKILL.md
verify: cd UI && npx biome check src/features/units src/app && npx tsc --noEmit && npx vitest run --project storybook src/features/units/SwapIdeas.stories.tsx && npx vitest run --project unit src/app/swaps.test.tsx src/app/app.test.tsx
---
On "Your list" the player gets ideas for weapon swaps. Texts (`list.ideas`), types, the query `swapsQuery`, mocks and tests are ready. Change none of them.

**`SwapIdeas.tsx`**
- Nothing at all when `ideas.swaps` is empty.
- A section with the title (h2), the intro, and the line about free points when `spare` is more than 0.
- One `<article>` for each swap, named after its unit (h3, a link is not needed). In this order: the unit, what to change (`swap`, or `add` without `from`), the price, `why`, the table, and `notCounted` when there is something.
- The price: more than 0 `costs`, 0 `free`, less than 0 `frees` with the number without its minus, null `unknown`.
- The table has the caption `texts.table` and the columns against, now, after. Each row: the target with `wounds(of)` in soft small text below it, `before`, `after`. After the last number stands a mark with its word: ▲ better, ▼ worse, = same. The mark is `aria-hidden`, the word is visible. Use the colors `text-hit` and `text-miss` as elsewhere, `text-soft` for the same.
- It has to fit a phone of 390 px.

**`ListPage.tsx`**
- Show it below the units. While it loads: nothing. When it fails: the `Notice` with `texts.ideas.failed` and a retry. The rest of the page does not wait for it.
- A new or forgotten list also refreshes `swapsQuery`.
