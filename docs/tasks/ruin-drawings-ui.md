---
role: implementer
level: 2
edit: UI/src/components/TableSketch.tsx
read: UI/src/components/TableSketch.stories.tsx, UI/src/i18n/en.ts, UI/src/api/schema.d.ts
verify: cd UI && npx biome check src/components && npx tsc --noEmit && npx vitest run --project storybook src/components/TableSketch.stories.tsx
---
`TableSketch` draws the table for a lesson step. Two new pictures need a drawing: `Hidden` and `Walls`. Texts and stories are ready, in both languages. Change neither. Same style as the others: seen from above, our own simple shapes, `Model`, the same classes and text size, inside the frame of 320 x 180.

**Hidden**, like `Arrival` with a ring:
- A ruin in the middle, drawn as in `Sight`: a raised rectangle with a thick wall line on two sides. Your model stands inside it.
- A large dashed ring (`stroke-accent`) around your model, with `15"` on the ring on a small panel-colored box, so that the line does not cross the number.
- One enemy inside the ring, with `✓` and `texts.Hidden.sees` next to it. One enemy outside the ring, with `✕` and `texts.Hidden.blind`.
- `texts.Hidden.ruin` at the ruin.

**Walls**:
- One long thick vertical wall in the middle (`stroke-line`, width 6), shorter than the frame, with `texts.Walls.wall` at its end.
- Above: your infantry as a `Model` at the left. A straight arrow to the right, through the wall. `texts.Walls.infantry` near it.
- Below: a vehicle at the left, a rounded rectangle about 34 x 20, `fill-bright`. Its arrow bends around the lower end of the wall and goes on to the right. `texts.Walls.vehicle` near it.
- Arrows as in `PileIn`: `fill-none stroke-accent`.

No text may touch a line, a model or another text, also in Spanish, where the texts are longer.
