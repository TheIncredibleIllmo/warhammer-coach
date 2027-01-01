---
role: tester
level: 1
edit: UI/src/features/units/PrintedStratagem.stories.tsx
read: UI/src/features/units/PrintedStratagem.tsx, UI/src/mocks/codex.ts, UI/src/components/CoachTip.stories.tsx
verify: cd UI && test -f src/features/units/PrintedStratagem.stories.tsx && npx biome check src/features/units/PrintedStratagem.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/units/PrintedStratagem.stories.tsx
---
Write one new file, `PrintedStratagem.stories.tsx`. Same form as the stories you read: `preview.meta`, `meta.story`, `Story.test`.

- Import `yours` and `other` from `@/mocks/codex`.
- The component is an `li`: give the meta a decorator that puts `<ul>` around the story.
- Two stories:
  - `NotCertain`: `stratagem: yours.stratagems[1]`
  - `CostMissing`: `stratagem: other.stratagems[0]`
- One test for each:
  - `NotCertain`: the texts `1 CP` and `Cost not readable on the photo. Check your codex.` are in the document.
  - `CostMissing`: the text `? CP` is in the document.

Change no other file.
