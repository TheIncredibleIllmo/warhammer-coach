---
role: implementer
level: 2
edit: UI/src/components/TableSketch.tsx, UI/src/components/TableSketch.stories.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/components/TableSketch.tsx, UI/src/components/TableSketch.stories.tsx, API/src/Api/Features/Lessons/Content/MoveLesson.cs, docs/spanish.md
verify: cd UI && npm run -s check && npx vitest run --project storybook src/components/TableSketch.stories.tsx && grep -q "'Sight'" src/components/TableSketch.tsx && grep -q "Sight" src/components/TableSketch.stories.tsx
---
The API sends a new drawing, `Sight`, with the step "Block their view" of the lesson about moving (rule 13.10): if every line between two models crosses a ruin, they cannot see each other.

Draw it in `TableSketch`, in the style of the others: our own simple shapes, seen from above, with the same `Model`, colors and text size.

- An enemy at the left. Two of your models at the right.
- A ruin in the middle: an area with a border and a thick wall in an L shape.
- A line from the enemy to your upper model passes clear above the ruin: "✓", it can be seen.
- A dashed line from the enemy to your lower model stops at the ruin: "✕", it cannot be seen. The line must really cross the area of the ruin.
- Short words next to them: the enemy, the ruin, seen, not seen. No text touches a line, a shape, another text or the edge, in both languages, on a drawing 340 pixels wide. Spanish is longer: check it.
- Color never carries the meaning alone, and never red against green.

Texts in `picture.Sight` in both languages, with a `label` that says the whole drawing in words for a player who cannot see it. Words from `docs/spanish.md`: ruin is "ruina", enemy is "enemigo".

Stories: `Sight` and `SightSpanish`, like the ones that exist.
