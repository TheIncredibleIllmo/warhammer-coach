---
role: implementer
level: 2
edit: UI/src/api/client.ts, UI/src/api/queries.ts, UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/mocks/handlers.ts, UI/src/mocks/data.ts, UI/src/features/units, UI/src/routes/list.tsx, UI/src/routeTree.gen.ts, UI/src/app/app.test.tsx, UI/src/app/pages.stories.tsx
read: UI/src/api/schema.d.ts, UI/src/features/player/PlayerForm.tsx, UI/src/features/player/PlayerPage.tsx, UI/src/features/player/playerSchema.ts, UI/src/components/Field.tsx, UI/src/components/Notice.tsx, docs/spanish.md, .agents/skills/ui-form/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit && npx vitest run --project storybook src/features/units src/app && grep -q "/list" src/features/units/UnitsPage.tsx && grep -q "army/list" src/mocks/handlers.ts
---
A new page `/list`: the player pastes the army list from the official app and sees at once what we understood. The types are in `schema.d.ts`: `getArmyList`, `saveArmyList`, `forgetArmyList` on `/api/army/list`. The API is being built at the same time, so work with mocks.

**Page**, from top to bottom:
1. Title "Your list", and one sentence: it comes first, before the list in the rules folder, and only stays on this computer.
2. What we play now: name, points of the limit ("980 of 1000 points"), detachments, and where it comes from (pasted, from your folder, or the practice army). When `inUse` is false, a clear `Notice`-like paragraph, not an error: we know too few of these units, so the lessons use the practice army until their datasheets are on this computer.
3. The units as a list: name and points. With an `id` it links to `/units/$id`. Without one it says "No datasheet yet" in words, not only by color.
4. The form: a large text area with a label, a short help text (in the official app: open the list, share or export it as text, copy, paste it here), and the button "Use this list". Zod: not empty, 20,000 characters at most. When the API refuses the text, show the `detail` of its answer at the field. After saving, the text area is empty and the page shows the new list.
5. When the source is `Saved`: a quiet button "Stop using this list". It asks once more in place ("Really stop?" with yes and no), no dialog.

After saving or forgetting, fetch everything that depends on the army again: list, army, units, lessons, stratagems.

`UnitsPage` gets a link to `/list` under its first sentence: "Change your list". No new tab in the bar.

**Texts** in both languages, plain and short, words from `docs/spanish.md`. **Mocks**: a list with invented names, one unit without a datasheet; PUT with a text that has no "Points" in it answers 400 with a `detail`; DELETE goes back to the practice army; `handlers()` starts fresh each time.

**Tests** in `app.test.tsx`: paste a list and see its units; a refused text shows the message of the API and keeps what was typed; stop using a list only after the second yes. **Stories** in `pages.stories.tsx`: the page with the practice army, and in Spanish.
