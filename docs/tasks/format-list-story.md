---
edit: UI/src/features/home/FormatList.stories.tsx
read: UI/src/features/home/FormatList.tsx, UI/src/components/FactList.stories.tsx, UI/src/mocks/data.ts
verify: cd UI && npx biome check --write src/features/home/FormatList.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/home/FormatList.stories.tsx
---
Create a Storybook story file for the `FormatList` component.

- Copy the structure of `FactList.stories.tsx`: import `preview` from `'../../../.storybook/preview'`, call `preview.meta({ component: FormatList })`, then `export const AllSizes = meta.story({ args: { formats } })`.
- Import `formats` from `'@/mocks/data'`.
- Import `expect` from `'storybook/test'`.
- Add one test: `AllSizes.test('marks only one size as playable', async ({ canvas }) => { ... })`. It expects `canvas.getAllByText('Training now')` to have length 1 and `canvas.getAllByText('Coming later')` to have length 2.
- Do not add decorators.
