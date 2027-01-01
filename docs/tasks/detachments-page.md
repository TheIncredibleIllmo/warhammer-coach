---
role: implementer
level: 2
tool: antigravity
edit: UI/src/features/units/DetachmentsPage.tsx, UI/src/features/units/DetachmentCard.tsx, UI/src/features/units/PrintedStratagem.tsx, UI/src/routes/detachments.tsx, UI/src/routeTree.gen.ts, UI/src/features/units/UnitsPage.tsx
read: UI/src/mocks/codex.ts, UI/src/app/app.test.tsx, UI/src/features/units/UnitPage.tsx, UI/src/features/units/AbilityCard.tsx, UI/src/features/stratagems/StratagemItem.tsx, UI/AGENTS.md
verify: cd UI && npm run check && npx vitest run --project unit
---
A page `/detachments` that explains the two detachments of a new player's list. The data, the texts (`useTexts().detachments`) and the tests in `app.test.tsx` exist; do not change them.

**Page** (`codexQuery`, loading and failed like `UnitPage`)
1. Link back to `/units`, title, intro.
2. Each detachment with `yours`, open, as a `section` named by its `h2`, with the words "In your list".
3. "Other detachments": note, then one closed `details` for each, its name in the `summary`.
4. "Rules for the whole army": one closed `details` for each, text with its line breaks and `lang="en"`.

Leave out a part that is empty. No detachments and no army rules: only the sentence `empty`.

**`DetachmentCard`** (used in 2 and 3)
- The rule with `AbilityCard`.
- Enhancements: `AbilityCard`, with the points, or `noPoints`, right above each card.
- Stratagems as a list. With `advice`: the existing `StratagemItem`. Else `PrintedStratagem`.

**`PrintedStratagem`**: an `li` with name, cost as `1 CP` or `? CP`, then when, target and effect as printed, `lang="en"`. Not `certain`: the sentence `checkCost`, in words, never by color alone. Also show `checkCost` under a `StratagemItem` whose stratagem is not certain.

**`UnitsPage`**: a link to `/detachments` beside "Change your list", in the same style.

Our own tokens only, and it must fit 320 px. No new colors, no icons.
