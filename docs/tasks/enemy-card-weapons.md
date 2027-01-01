---
role: implementer
level: 2
edit: UI/src/features/enemies/EnemyCard.tsx, UI/src/features/enemies/EnemyCard.stories.tsx, UI/src/features/lessons/AttackPicker.tsx
read: UI/src/app/enemies.test.tsx, UI/src/mocks/opponents.ts, UI/src/i18n/en.ts
verify: cd UI && npx biome check src/features && npx tsc --noEmit && npx vitest run --project unit src/app/enemies.test.tsx && npx vitest run --project storybook src/features/enemies src/features/lessons/AttackPicker.stories.tsx
---
The card of an enemy unit gets clearer. The texts (`enemies` in `src/i18n`), types and mocks are ready. Change no text and no test in `enemies.test.tsx`.

In `EnemyCard.tsx`:
1. The job line is a link to `/plan` (icon and text inside, `min-h-11`, underlined like the other link, color `text-soft`).
2. `texts.notCounted` is a plain sentence now. Show it when `answer.notCounted.length > 0`, and never the names.
3. The link into the lesson reads `texts.tryIt(answer.weapon)`, its `aria-label` is `texts.tryWith(answer.weapon, answer.name, enemy.name)`.
4. The small box with the lit number shows `texts.lit[label]` under the value (`text-xs text-soft`), when there is a word for it.
5. Inside `details`, between the numbers and the abilities: when `enemy.weapons` is not empty, a heading line `texts.weapons` and a list (`ul` with `aria-label={texts.weapons}`). Each item is a small panel like the numbers: `texts.carries(name, count)` in bold, then `texts.reach(range)`, then `texts.hits(weapon)`. One column on a phone, two from `sm`.

In `AttackPicker.tsx`: on a desktop the three boxes are equally wide and cut off long unit names. Make the boxes of both units wider than the one of the weapon, with a Tailwind grid template from `sm`. On a phone nothing changes.

Update `EnemyCard.stories.tsx` to the new texts, and let one story open the details and find the weapon `Winch Gun`.
