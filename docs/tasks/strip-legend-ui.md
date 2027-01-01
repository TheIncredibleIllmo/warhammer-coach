---
role: implementer
level: 2
edit: UI/src/components/TableStrip.tsx, UI/src/components/TableSketch.tsx
read: UI/src/components/TableStrip.stories.tsx, UI/src/components/TableSketch.stories.tsx, UI/src/mocks/strips.ts, UI/src/i18n/en.ts
verify: cd UI && npx biome check src/components && npx tsc --noEmit && npx vitest run --project storybook src/components/TableStrip.stories.tsx src/components/TableSketch.stories.tsx
---
A beginner did not understand three things in our drawings. The texts (`strip.stoodHere`, `strip.removed`) and the tests are ready: change neither.

**`TableStrip.tsx`**
1. Both objectives look the same. The middle objective gets a second, smaller diamond inside the first one. The near one stays as it is. Both in the drawing and in the list below it, because both use `Shape`. Give the `<path>` of the middle one `data-shape="middle"`.
2. The list below the drawing gets one more line while a unit shows where it stood (`from` is a number): the faint shape of that unit, then `texts.stoodHere`. One line, even when two units moved. Mark the `<li>` with `data-legend="from"`.
3. When a unit is gone, its own line in the list shows the crossed-out, faint shape as in the drawing, and after its name `texts.removed`, in the soft color. Draw the cross in one place only and use it in both.

**`TableSketch.tsx`**
4. In the picture `Charge`, both dice show dots, so it looks like a finished roll. Each of them shows a question mark instead, in the middle of the dice, `fontSize="16"`, bold, `fill-bright`. `Die` loses its dots and the parameter for them.

It has to fit a phone of 390 px. Colors only from our tokens, and no color without a shape or a word.
