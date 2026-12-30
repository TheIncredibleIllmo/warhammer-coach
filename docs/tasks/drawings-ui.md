---
role: implementer
level: 2
edit: UI/src/components/TableSketch.tsx, UI/src/components/TableSketch.stories.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/api/schema.d.ts, UI/src/features/lessons/LessonStep.tsx, docs/spanish.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project storybook src/components/TableSketch.stories.tsx && npx vitest run --project unit
---
`TableSketch` draws the table for a lesson step. The type `Picture` in `schema.d.ts` has three new values. Draw them in the same style, with the pieces that exist (`Model`, dashed enemies, the same classes), and add their texts in both languages like the others: a `label` for screen readers and short words inside the drawing.

1. **Threat:** how far an enemy reaches in one turn. An enemy at the left. From it an arrow to the right in two parts, one after the other: first "its move" (solid), then "its charge" (dashed). One of your models stands inside the reach, marked ✕ and "in reach", another one beyond the arrow, marked ✓ and "safe". No numbers in the drawing: they change with each unit, and the step says them.
2. **Arrival:** a unit from reserve may land only farther than 8" from every enemy. An enemy in the middle with a large dashed ring around it and `8"` on the ring. One of your models outside the ring, ✓ "may land here", one inside, ✕ "too close". The word ✕ or ✓ always comes with text.
3. **PileIn:** two of your models already touch or almost touch an enemy, two others stand behind them. A short arrow from each of those two toward the enemy, `3"` beside it, "up to 3\" closer". The models that touch have no arrow.

Watch the space: the drawing is 320 by 180 and is shown 390 px wide on a phone. No text may touch another text, a model, a line or the border. Spanish words are longer: check them too. Do not change the six drawings that exist.

Stories: one for each new drawing in English and one in Spanish.
