---
role: implementer
level: 2
tool: antigravity
edit: UI/src/features/battlefield/BattlefieldPage.tsx, UI/src/features/battlefield/MatchupCard.tsx, UI/src/features/battlefield/TableCard.tsx, UI/src/features/battlefield/ScoreList.tsx, UI/src/routes/battlefield.tsx, UI/src/routeTree.gen.ts, UI/src/features/units/UnitsPage.tsx
read: UI/src/mocks/battlefield.ts, UI/src/app/app.test.tsx, UI/src/features/units/DetachmentsPage.tsx, UI/src/features/units/AbilityCard.tsx, UI/AGENTS.md
verify: cd UI && npm run check && npx vitest run --project unit
---
A page `/battlefield` for a new player: which mission do I get against this opponent, how do I score, and how far is it to the middle? Data, texts (`useTexts().battlefield`) and tests in `app.test.tsx` exist; do not change them.

**`BattlefieldPage`** (`battlefieldQuery`, loading and failed like `DetachmentsPage`)
1. Link back to `/units`, title, and the sentence `source`.
2. `plays` and `pick`, then one button for each opponent: `aria-pressed`, at least 44 px high. The chosen one is marked by border and weight, not by color alone. Nothing is chosen at first. Keep the choice in `useState`.
3. The `MatchupCard` of the chosen opponent.
4. Secondary missions with their note: one closed `details` each, the name in the `summary`, then `means` and `ScoreList`.

No matchups but secondaries: `unknown` instead of 2 and 3. Neither: only title and `empty`.

**`MatchupCard`**: "Your mission" and its name as `h2`, `ScoreList`, the example in the same box as in `AbilityCard`, then a `TableCard` for each table.

**`ScoreList`**: a list with when, what and `points(...)`.

**`TableCard`**: a `section` named by its `h3` (`table(number, deployment)`). The picture from `mapUrl`, `alt` from `map`, lazy, full width up to 32rem. When it fails: the sentence `noMap` instead. With a `homeDistance`: `far`, a list with each unit, its speed and its moves, and `straight`. Without one: none of these.

**`UnitsPage`**: a link to `/battlefield` beside the detachments link, same style.

Our own tokens only, and it must fit 320 px.
