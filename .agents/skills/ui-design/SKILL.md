---
name: ui-design
description: The look, wording and accessibility rules of the UI. Read before creating or restyling anything a player sees.
---

# UI design

The app looks like a hobby table: cutting mat, tape measure, bone dice, index cards. New screens use the same objects.

## Look
- Tokens live in `UI/src/styles.css`. Use them (`bg-mat`, `text-bone`, `bg-tape`). No hex values and no default Tailwind colours; they are switched off.
- `tape` yellow means "act here" or "progress". One primary button per screen.
- `font-gauge` (Barlow Condensed) for numbers, titles and buttons. `font-body` for sentences.
- Questions are printed on a bone card. Results and errors sit on `mat-deep`.
- Draw our own art. Never use Games Workshop logos, symbols, characters or artwork.

## Colour-blind safe
- `hit` is blue and `miss` is orange. Never pair red with green.
- Never rely on colour alone: add a word, an icon and a different line style.

## Motion
- Use Motion for one clear moment per screen: the tape pulling out, the die tumbling, the card arriving.
- 200 to 400 ms, except the tape. `MotionConfig reducedMotion="user"` already covers the app.

## Words
- Short and plain. Buttons say what happens: "Next card", not "Continue".
- Errors say what failed and what to do. No blame and no jokes.
- Explain rules in our own words and give the section number. Never paste rulebook text.

## Layout
- Phone first: it must work at 390 px beside a gaming table. Touch targets are at least 44 px.
- Everything works with the keyboard and shows focus.

## Figma
Optional, for exploring a new screen before building it. Storybook is the source of truth, so never keep a design only in Figma.
