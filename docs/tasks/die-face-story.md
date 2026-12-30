---
edit: UI/src/components/DieFace.stories.tsx
read: UI/src/components/DieFace.tsx, UI/src/components/FactList.stories.tsx
verify: cd UI && npx biome check --write src/components/DieFace.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/components/DieFace.stories.tsx
---
Create a Storybook story file for the `DieFace` component.

- Copy the structure of `FactList.stories.tsx`. Import `preview` from `'../../.storybook/preview'`.
- Import `expect` from `'storybook/test'`.
- `export const One = meta.story({ args: { value: 1 } })` and `export const Six = meta.story({ args: { value: 6 } })`.
- Test on `One`, named `'has one pip'`: `canvasElement.querySelectorAll('circle')` has length 1.
- Test on `Six`, named `'has six pips'`: the same selector has length 6.
- The test function receives `{ canvasElement }`.
- Do not add decorators.
