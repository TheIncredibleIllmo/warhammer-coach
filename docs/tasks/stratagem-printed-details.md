---
role: implementer
level: 2
edit: UI/src/features/units/DetachmentCard.tsx, UI/src/features/units/PrintedStratagem.tsx, UI/src/features/units/PrintedDetails.tsx
read: UI/src/features/units/DetachmentCard.test.tsx, UI/src/features/stratagems/StratagemItem.tsx, UI/src/mocks/codex.ts, UI/AGENTS.md
verify: cd UI && npm run check && npx vitest run --project unit
repeat: cd UI && npx vitest run --project unit src/features/units/DetachmentCard.test.tsx
---
Two review findings on the detachments page. The failing tests in `DetachmentCard.test.tsx` and the text `useTexts().detachments.printed` exist; change neither.

1. A stratagem with coaching advice shows only the advice. The player must also be able to check what is printed.
2. A stratagem without a cost (`cost` is `null`) shows `? CP` but not the sentence `checkCost`, when `certain` is true.

**`PrintedDetails`** (new file): the `dl` with when, target and effect that `PrintedStratagem` has now, moved here unchanged. Both places use it.

**`DetachmentCard`**, a stratagem with advice: one `li` holding
- the existing `StratagemItem` inside a `ul`,
- `checkCost` when the cost is not certain or is `null`,
- a closed `details` whose `summary` is `printed`, holding the printed cost (`1 CP` or `? CP`) and `PrintedDetails`.

**`PrintedStratagem`**: show `checkCost` when not `certain` or `cost` is `null`.

Keep the rule for these two conditions and the cost label in one place, not twice. Our own tokens only, it must fit 320 px, no new colors and no icons. Do not change `StratagemItem`.
