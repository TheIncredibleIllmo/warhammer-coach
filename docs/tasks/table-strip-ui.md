---
role: implementer
level: 3
edit: UI/src/components/TableStrip.tsx, UI/src/features/lessons/LessonPlayer.tsx
read: UI/src/components/DistanceLine.tsx, UI/src/components/TableSketch.tsx, UI/src/components/TableStrip.stories.tsx, UI/src/mocks/strips.ts, UI/src/i18n/en.ts, UI/src/features/lessons/LessonStep.tsx, docs/decisions/table-strip.md
verify: cd UI && npx biome check src/components src/features/lessons && npx tsc --noEmit && npx vitest run --project storybook src/components/TableStrip.stories.tsx src/features/lessons/LessonPlayer.stories.tsx
---
Draw the table as one line, to scale: who stands where in a turn. Texts (`strip` in `src/i18n`), types, mocks and tests are ready. Change none of them.

## `TableStrip.tsx`
A panel like the one of `DistanceLine`. Three parts, from top to bottom:
1. `texts.yours` on the left and `texts.theirs` on the right, small and soft.
2. One `svg`, `role="img"`, full width, `viewBox` 340 wide and at most 120 high. Its `aria-label` is `texts.label(...)` with one sentence for each spot, ordered from left to right: `texts.at(name, at)`, or `texts.gone(name)` when it is gone. Joined with a space. A place in inches becomes `at / length` of the width, with a margin of 12 on both sides so that no mark is cut off.
   - A base line with a small tick every 6 inches, as in `DistanceLine`.
   - Three rows, so that marks never cover each other: the holder in the first, the fighter and the enemy in the second, both objectives on the base line.
   - Marks differ by shape and not only by color: holder a filled circle, fighter a filled square, enemy a circle with a dashed edge (as `Model` in `TableSketch`), objectives a diamond in `accent` with no fill. The yours are `fill-bright`.
   - `from`: a faint mark of the same shape there (`data-from`), and a thin arrow to the new place.
   - `gone`: the mark is faint and has a cross in `miss` (`data-gone`).
   - `measure`: a thin line in `accent` between both marks, in their row or between their rows, and the number (`15"`, bold, `font-gauge`) in the middle with a small `fill-panel` rectangle behind it. It must stay readable when the distance is only 4 inches: then put it above the line.
3. A legend that wraps: for each spot its shape, small, and its name. No other labels on the drawing. Share the shapes with the drawing through one small component.

A mark slides to its place in 400 ms with a CSS transition on `transform`, and not at all with `motion-reduce`.

## `LessonPlayer.tsx`
Between the unit cards and `LessonStep`. Until the step is settled (`settled(index)`), show the strip of the step before, without its `from`; then the own one. The first step shows its own. Nothing when the step has no strip.
