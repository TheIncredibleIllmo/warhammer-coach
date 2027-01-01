---
role: tester
level: 2
edit: UI/src/features/battlefield/MatchupCard.stories.tsx
read: UI/src/features/battlefield/MatchupCard.tsx, UI/src/features/battlefield/TableCard.tsx, UI/src/mocks/battlefield.ts, UI/src/features/units/DetachmentCard.stories.tsx, UI/src/i18n/en.ts
verify: cd UI && test -f src/features/battlefield/MatchupCard.stories.tsx && npx biome check src/features/battlefield/MatchupCard.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/battlefield/MatchupCard.stories.tsx
---
The battlefield page has no stories. Write one new file, `MatchupCard.stories.tsx`, in the form of `DetachmentCard.stories.tsx` (no query client is needed).

Use the two matchups of `battlefield` in `@/mocks/battlefield`. TypeScript does not know that they exist, so throw an error when one is missing, as other stories do.

- `WithExample`: the first matchup. Tests: the mission `Quiet Night` is a heading, the text of its example is shown, both tables are headings, and the second table, which has no home distance, shows no list of units.
- `WithoutExample`: the second matchup. Test: the word above an example (`battlefield.example` in `en.ts`) is not in the document.

The maps do not load in a story. Do not test the picture, and do not wait for it: a test must pass with the picture and with the sentence shown in its place.
Change no other file.
