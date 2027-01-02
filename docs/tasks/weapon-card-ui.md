---
role: implementer
level: 2
edit: UI/src/features/units/WeaponCard.tsx, UI/src/features/units/WeaponCard.stories.tsx, UI/src/features/units/AbilityCard.tsx, UI/src/features/units/AbilityCard.stories.tsx, UI/src/features/units/AbilityExample.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/battlefield/MatchupCard.tsx, UI/src/features/battlefield/MatchupCard.stories.tsx, UI/src/features/units/DetachmentCard.stories.tsx, UI/src/api/client.ts
read: UI/src/app/app.test.tsx, UI/src/app/unit-window.stories.tsx, UI/src/mocks/lessons.ts, UI/src/components/SmallWindow.tsx, UI/src/components/Words.tsx, UI/src/components/ExampleSums.tsx, UI/src/i18n/en.ts, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npm run -s test:unit && npx vitest run --project storybook src/features/units src/features/battlefield src/app
---
A beginner opens a unit and must see at once what to attack with each weapon. The tests in `app.test.tsx` and `unit-window.stories.tsx` are the specification. All texts exist in `units`; add none.

1. **`AbilityExample({ example })`**: the calm box "Example" that `AbilityCard` has now: the text, then `ExampleDice`, `ExampleSums`, `DistanceLine`, whatever is set. `AbilityCard` and `MatchupCard` use it.
2. **`AbilityCard`**: no weapons line any more. Under the example: `<Words words={ability.words ?? []} />`.
3. **`WeaponCard({ modes })`** takes all profiles of one weapon. An `<article>` named by its `h3`, `modes[0].weapon`, and "You have 5" once. With several modes: `texts.pickMode`, then each mode under an `h4` with its `mode`. With one profile there is no mode heading. For each mode, in this order:
   - `inWords`, the tiles with the numbers, and directly under them the fold "What the numbers mean".
   - Abilities: `texts.weaponAbilities`, then one `SmallWindow` per keyword in a row that wraps. Inside: `means`, `AbilityExample`, `Words` with `inWindow`, `RuleRef`.
   - The heading `whatToShoot` or `whatToFight`, `oneTurn(count)`, and a list: for each target its name, the word of `strength`, `best` when it is the best, the `result` in bold, and `facts` small and soft. No bars and no decimals. The best target has an accent border and the word, never only the color. Then `usually`, small, once per card. Then `notCounted`.
4. **`UnitPage`**: group the weapons by `weapon` and `melee`, in the order they come. Delete the part "On its weapons". Weapons stand before the abilities of the unit.
5. Stories: one weapon, several of them, modes, no ability, nothing it is good against. In Spanish too.

Calm: few borders, no box in a box in a box. Readable at 320 px.
