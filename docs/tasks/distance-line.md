---
role: implementer
level: 2
edit: UI/src/components/DistanceLine.tsx
read: UI/src/components/DistanceLine.stories.tsx, UI/src/components/ProgressBar.tsx, UI/src/components/TableSketch.tsx, .agents/skills/ui-design/SKILL.md
verify: cd UI && npx biome check src/components/DistanceLine.tsx && npx vitest run --project storybook src/components/DistanceLine.stories.tsx && npx tsc --noEmit 2>&1 | (! grep "components/DistanceLine")
---
Many abilities depend on a distance: twice the dice within half range, no landing within 8". Draw that as a measuring tape a new player understands at once.

Create `UI/src/components/DistanceLine.tsx` with `type Props = { mark: number; end: number; near: string; far: string }`. The stories file says what it must do.

- A tape from 0" to `end`, with a clear line at `mark`, drawn to scale. The part up to `mark` carries the attribute `data-near` and its width in percent.
- A figure of a shooter or unit at 0" (reuse the round model of `TableSketch.tsx` as a small own SVG shape) and small ticks every 6".
- `0"`, `mark"` and `end"` stand at their places. `near` and `far` stand under their part, as readable text of at least 14 px, also when one part is narrow. Nothing overlaps at 320 px width.
- The two parts differ by pattern or line style, not only by color.
- `role="group"` with the label from the story.

I will look at the picture, so make it look good at 320 px and at 700 px.
