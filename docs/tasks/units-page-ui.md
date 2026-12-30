---
role: implementer
edit: UI/src/features/units/UnitsPage.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/units/WeaponCard.tsx, UI/src/features/units/WeaponCard.stories.tsx, UI/src/routes/units.index.tsx, UI/src/routes/units.$id.tsx, UI/src/routes/__root.tsx, UI/src/app/pages.stories.tsx, UI/src/routeTree.gen.ts
read: UI/src/app/app.test.tsx, UI/src/api/client.ts, UI/src/api/queries.ts, UI/src/i18n/en.ts, UI/src/mocks/lessons.ts, UI/src/features/stratagems/StratagemsPage.tsx, UI/src/components/Figure.tsx, UI/src/components/ProgressBar.tsx, .agents/skills/ui-feature/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit -t "finds a unit" && npx vitest run --project storybook src/features/units src/app
---
The player wants one place that explains every weapon and ability of each unit in their army. Queries, texts and mocks exist. Do not change a text, a mock or a test outside the stories. `npm run check` writes `routeTree.gen.ts`.

Tab: `__root.tsx` gets a fifth tab `units` to `/units`, between practice and stratagems, with a simple shield icon in the style of the others. Five tabs must fit at 390 px in Spanish without a second line: `text-xs` on phones.

`UnitsPage` (`/units`, `armyQuery`): heading `app.units`, `units.intro`, the text `units.practice` when `isYours` is false, then a list of links to `/units/$id` with the `Figure`, the name and the number of models. Loading, and an error with retry, as in `StratagemsPage`.

`UnitPage` (`/units/$id`, `unitQuery`), in this order:
1. A link back, `units.all`. The figure, the name as `h1`, the number of models.
2. `units.stats`: every number with its label and what it means, in a grid of small boxes.
3. `units.abilities`: for each ability its name and `plain`. The printed `text` is in a `details` with the summary `units.printed`, with line breaks kept and `lang="en"`. Without `plain`, show `units.noPlain` and the printed text right away. Then each of `core` with its name and `means`.
4. `units.shooting`, then `units.fighting`: a `WeaponCard` for each weapon with a `count` above 0. Leave out a heading without weapons.
5. `units.other` in a `details`, with `otherNote`: a `WeaponCard` for the rest. Only when there are any.
6. `units.swaps`: the list, with line breaks kept and `lang="en"`. Only when there are any.

`WeaponCard({ weapon })`: the name, `carried(count)` when it is above 0, and `inWords`. Then the numbers as on a datasheet: label above value, in `font-gauge`, wrapping on phones. Then each keyword as a line: its name in bold and `means`. Then `against`: `againstAll` when count is above 1, otherwise `againstOne`, and for each target its name, the number with 1 decimal and a bar in proportion to the highest number of this weapon (no bar when all are 0). The best one also has the word `best`, not only a color. Bars are `aria-hidden`: the number says it. Then `notCounted`, when there are any. Last, a `details` with `units.numbers` that lists label and `means`.

Numbers in the language of the app: "4,2" in Spanish (`Intl.NumberFormat`; Latin America may use a dot, so take what `es-419` gives).

Stories: `WeaponCard` for the three weapons of `walkerGuide`, with a test that the best target is named in words. In `pages.stories.tsx`: Units, UnitsOffline, Unit, and UnitSpanish, in the style of the others.
