---
role: implementer
level: 2
edit: UI/src/features/lessons/AttackPicker.tsx, UI/src/features/lessons/AttackPicker.stories.tsx
read: UI/src/app/enemies.test.tsx, UI/src/mocks/opponents.ts, UI/src/api/queries.ts, UI/src/i18n/en.ts
verify: cd UI && npm run -s check && npx vitest run --project unit src/app/enemies.test.tsx -t "offers enemy units|still lets the player" && npx vitest run --project unit src/app/app.test.tsx && npx vitest run --project storybook src/features/lessons/AttackPicker.stories.tsx
---
In the attack lessons the player chooses their unit, a weapon and an enemy. The enemy may now also be a unit of an enemy army (`opponentsQuery`).

- Only the select `picker.enemy` changes: one `optgroup` with `picker.yours` and the units of the player, then one for each enemy army with its name and units. The value is the id of the unit.
- Enemy units never appear under `picker.unit`.
- While the enemy armies load, or when they fail, the player's own units can be chosen as before. No error message: this is an extra.
- A lesson that is already played against an enemy unit shows that unit as chosen. When the enemy armies are not there, its name is missing: then keep the select usable, and do not change the draft by yourself.

Extend the story `Open` with one check: the group `Dock Strike` is in the enemy select. Change no texts and no mocks.
