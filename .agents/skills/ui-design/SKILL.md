---
name: ui-design
description: The look, wording and accessibility rules of the UI. Read before creating or restyling anything a player sees.
---

# UI design

Dark and calm. The player reads this for an hour, often at night beside a table, so nothing shouts. How we teach: `docs/product.md`.

## Look
- Tokens live in `UI/src/styles.css`. Use them and nothing else: no hex values, and the default Tailwind colors are switched off.

  | Token | For |
  | :--- | :--- |
  | `page`, `panel`, `raised` | Background, a box on it, something marked inside a box |
  | `line` | Borders |
  | `bright`, `soft` | Main text, side text |
  | `accent` | Act here, or you are here. Little of it: one filled button per screen |
  | `hit`, `miss` | A result, always together with a word or a mark |

- Boxes are flat: thin borders, no shadows, no patterns, no gradients.
- `font-body` for all text. `font-gauge` (Barlow Condensed) only for numbers from a datasheet or a score.
- Draw our own art (`Figure`). Never use Games Workshop logos, symbols, characters or artwork.

## Color-blind safe
- `hit` is blue and `miss` is orange. Never pair red with green.
- Never rely on color alone: add a word, a mark and a different line style.

## Motion
- Only dice move, 350 ms. Cards may slide in for 200 ms. Nothing loops.
- `MotionConfig reducedMotion="user"` covers Motion. CSS transitions need `motion-reduce`.

## Words
- No text in a component: it goes in `src/i18n/en.ts` and `es.ts`. American English, Mexican Spanish with "tú" (`docs/spanish.md`). Spanish is longer, so check the layout in both.
- Follow `docs/wording.md` and run `tools/wording.py` on the file: short sentences, "dice" also for one, each game word explained the first time it appears on a screen.
- Buttons say what happens: "Next step", not "Continue".
- Errors say what failed and what to do. No blame and no jokes.
- Explain rules in our own words and name the section with `RuleRef`. Never paste rulebook text.

## Layout
- Phone first: it must work at 390 px beside a gaming table. Touch targets are at least 44 px.
- Tabs sit at the bottom on phones and at the top on wider screens.
- Everything works with the keyboard and shows focus.

## Figma
Optional, for exploring a new screen before building it. Storybook is the source of truth, so never keep a design only in Figma.
