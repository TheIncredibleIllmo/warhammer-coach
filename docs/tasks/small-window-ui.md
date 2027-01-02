---
role: implementer
level: 2
tool: antigravity
edit: UI/src/components/SmallWindow.tsx, UI/src/components/SmallWindow.stories.tsx, UI/src/components/ExampleSums.tsx, UI/src/components/ExampleSums.stories.tsx, UI/src/components/Words.tsx, UI/src/components/Words.stories.tsx, UI/src/components/ExampleBars.tsx, UI/src/components/ExampleBars.stories.tsx
read: UI/src/components/DistanceLine.tsx, UI/src/components/DistanceLine.stories.tsx, UI/src/app/unit-window.stories.tsx, UI/src/i18n/en.ts, .agents/skills/ui-component/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && test ! -e src/components/ExampleBars.tsx && npx biome check src/components && npx vitest run --project storybook src/components/SmallWindow src/components/ExampleSums src/components/Words
---
Three small components for the unit page. Other files do not compile yet: that is the next task. Texts exist in `units` of `i18n/en.ts` and `es.ts`; add none.

1. **`SmallWindow({ title, children })`**: a button with the `title`, and a native `<dialog>` opened with `showModal()`.
   - Button: at least 44 px high, dotted underline or a thin border, clearly something to tap.
   - Window: on a phone at the bottom over the full width, from 640 px in the middle, at most `max-w-lg`. At most 85% of the height, and it scrolls inside. `panel` background, `line` border, a dark see-through backdrop. Title as `h2`, which names the dialog (`aria-labelledby`), and a button `texts.close`, always in sight.
   - Closes with the button, a tap on the backdrop, and Escape. Listen to the key too: a test only sends the key. Focus goes back to the button that opened it.
   - Its content is in the page only while it is open. The page behind does not scroll meanwhile.
   - No hover, no animation longer than 200 ms, none with reduced motion.
2. **`ExampleSums({ sums })`**: a list, one `<li>` for each sum: `when` in soft small text, under it `texts.sum(parts, result)` with the result in bold. One line of text for the reader: "8 attacks + 2 from RAPID FIRE = 10 dice".
3. **`Words({ words, inWindow })`**: nothing when empty. Otherwise the small label `texts.words`, then each word. On a page each one is a `SmallWindow` with its name as title. With `inWindow` each one is a `<details>`, because a window never opens a second one. The content is `means`, and `choices` as a `<dl>`: each pair in a `<div>` with the name in bold and what it does.
4. Delete `ExampleBars.tsx` and its stories.

Stories for each, in English and Spanish, with tests of what a player does: open, close in all three ways, focus back, choices. I look at them at 390 and 1280 px.
