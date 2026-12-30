---
edit: UI/src/app/App.stories.tsx
read: UI/src/app/preferences.ts
verify: cd UI && npx biome check --write src/app/App.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/app/App.stories.tsx && test $(grep -c "useSpanish" src/app/App.stories.tsx) -ge 7
---
Add Spanish stories to the existing file. Do not change or remove anything that is there.

1. Add `import { usePreferences } from './preferences'` after the import of `createApp`.
2. Below `export const Settings = ...` add this helper:
   `const useSpanish = () => { usePreferences.setState({ language: 'es-419' }) }`
3. Below the helper add six stories, each with `beforeEach: useSpanish`:
   - `HomeSpanish` with path `/`
   - `LessonSpanish` with path `/lesson/shoot`
   - `PracticeSpanish` with path `/practice`
   - `DrillSpanish` with path `/train`
   - `StratagemsSpanish` with path `/stratagems`
   - `SettingsSpanish` with path `/player`
   Example: `export const HomeSpanish = meta.story({ args: { path: '/' }, beforeEach: useSpanish })`
4. At the end of the file add two tests:
   - `HomeSpanish.test('shows the start button in Spanish', ...)`: `await canvas.findByRole('link', { name: 'Empezar lección' })` is visible.
   - `SettingsSpanish.test('shows the form in Spanish', ...)`: `await canvas.findByRole('button', { name: 'Guardar ajustes' })` is visible.
