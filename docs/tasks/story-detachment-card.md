---
role: tester
level: 1
edit: UI/src/features/units/DetachmentCard.stories.tsx
read: UI/src/features/units/DetachmentCard.tsx, UI/src/mocks/codex.ts, UI/src/features/units/AbilityCard.stories.tsx
verify: cd UI && test -f src/features/units/DetachmentCard.stories.tsx && npx biome check src/features/units/DetachmentCard.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/units/DetachmentCard.stories.tsx
---
Write one new file, `DetachmentCard.stories.tsx`. Copy the form of `AbilityCard.stories.tsx`, with the same `QueryClientProvider` decorator.

- Import `yours` and `other` from `@/mocks/codex`.
- Two stories:
  - `Yours`: `detachment: yours`
  - `WithoutEnhancements`: `detachment: other`
- One test for each:
  - `Yours`: the texts `15 points` and `Points: look in the official app` are in the document.
  - `WithoutEnhancements`: `canvas.queryByText('Enhancements: upgrades for one character')` is not in the document.

Change no other file.
