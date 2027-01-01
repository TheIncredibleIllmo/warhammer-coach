---
role: implementer
level: 2
edit: UI/src/components/Button.tsx, UI/src/features/lessons/LessonStep.tsx, UI/src/features/lessons/LessonPlayer.tsx, UI/src/app/lesson-focus.test.tsx
read: UI/src/app/at-most.test.tsx, UI/src/mocks/lessons.ts
verify: cd UI && test -f src/app/lesson-focus.test.tsx && npx biome check src && npx tsc --noEmit && npx vitest run --project unit && npx vitest run --project storybook src/features/lessons
repeat: cd UI && npx vitest run --project unit src/app/lesson-focus.test.tsx
---
On a phone, after an answer or a roll, the lesson page jumps down and the table drawing above leaves the screen just when it changes. The cause: `autoFocus` on the roll button and on the next button scrolls to it.

1. Both buttons still get the keyboard focus at the same moments, but the page does not move: focus them with `preventScroll: true`. Do it once, in `Button`, as a prop (for example `focusInPlace`), and stop passing `autoFocus` in the two lessons files. Other users of `Button` do not change.
2. In `LessonStep`, the list of numbers uses `of` and `label` as its key, and two entries can have both the same ("your total" and "total of your opponent"). React then prints "two children with the same key". Make the key unique.

Tests, `lesson-focus.test.tsx`, built like `at-most.test.tsx` with a small lesson of its own:
- after an answer, the roll button has the focus, and `HTMLElement.prototype.focus` was called with `preventScroll: true`
- after the roll, the next button has the focus in the same way
- a step with two looks of the same `of` and `label` logs no error on `console.error`
