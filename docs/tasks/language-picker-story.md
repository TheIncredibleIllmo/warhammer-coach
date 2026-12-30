---
edit: UI/src/features/player/LanguagePicker.stories.tsx
read: UI/src/features/player/LanguagePicker.tsx, UI/src/features/player/FormatList.stories.tsx, UI/src/app/preferences.ts
verify: cd UI && npx biome check --write src/features/player/LanguagePicker.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/player/LanguagePicker.stories.tsx
---
Create a Storybook story file for the `LanguagePicker` component.

- Copy the structure of `FormatList.stories.tsx`. Import `preview` from `'../../../.storybook/preview'`.
- Import `expect` from `'storybook/test'` and `usePreferences` from `'@/app/preferences'`.
- The component has no props, so the story is `export const Languages = meta.story({})`.
- In `preview.meta({ ... })` add `beforeEach: () => usePreferences.setState({ language: 'en-US' })`, wrapped in braces so it returns nothing.
- Add one test with `Languages.test('changes the language at once', async ({ canvas, userEvent }) => { ... })` that does this in order:
  1. The radio named `English (USA)` is checked (`canvas.getByRole('radio', { name: 'English (USA)' })`, `toBeChecked()`).
  2. The text `Language` is visible.
  3. Click the radio named `Español (Latinoamérica)`.
  4. That radio is now checked and the English one is not checked.
  5. The text `Idioma` is visible.
- Use `await` before every `userEvent` call and every `expect`.
