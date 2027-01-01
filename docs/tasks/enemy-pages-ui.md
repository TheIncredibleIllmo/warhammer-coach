---
role: implementer
level: 2
edit: UI/src/features/enemies/EnemiesPage.tsx, UI/src/features/enemies/EnemyPage.tsx, UI/src/features/enemies/EnemyCard.tsx, UI/src/features/enemies/EnemyCard.stories.tsx, UI/src/components/RoleIcon.tsx, UI/src/features/units/PlanPage.tsx, UI/src/features/units/UnitsPage.tsx, UI/src/routes/enemies.index.tsx, UI/src/routes/enemies.$id.tsx, UI/src/routeTree.gen.ts
read: UI/src/app/enemies.test.tsx, UI/src/mocks/opponents.ts, UI/src/features/units/UnitPage.tsx, UI/src/features/battlefield/MatchupCard.stories.tsx, UI/src/routes/units.$id.tsx, UI/src/routes/units.index.tsx, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit src/app/enemies.test.tsx -t "^(?!.*(offers enemy units|still lets the player))" && npx vitest run --project unit src/app/app.test.tsx && npx vitest run --project storybook src/features/enemies
---
Two new pages. Texts (`enemies` in `en.ts`), queries, mocks and tests exist. Do not change them.

**`/enemies`:** title, intro, one link for each army with name, `plays` and `size`. On the units page, a link `enemies.link` beside the others.

**`/enemies/$id`:** link back, name, `plays`. Then once, in quiet text: `source` for a real army or `invented` for the other, and `average`. Then one `EnemyCard` for each unit.

**`EnemyCard`** is an `article` named by its heading, in this order, and nothing else in view:
1. Drawing (`Figure`), name, `facts`.
2. `watchOut` as a small label, then the sentence of the API. If `lit` is set, that stat (label and value) stands beside it.
3. For the first answer `answer`, for a second one `second`: the sentence `usually` (`of` is the wounds of the enemy unit), the job with its icon and the name from `plan.roles`, `notCounted` only when there is something, and the link `tryIt`, with `tryWith` as its accessible name, only when `weapon` is set. It opens `/lesson/fight` for melee, else `/lesson/shoot`, with unit, weapon and target. No answer: `nobody`.
4. A closed `details` with `numbers`: all stats as on `UnitPage`, then the names of the abilities.

`RoleIcon` moves out of `PlanPage.tsx` into `components/`, unchanged. Quiet and dark, one column, no new colors. Color never carries meaning alone. Long names must wrap at 390 px.
Two stories: a crowd, and the crane with two answers.
