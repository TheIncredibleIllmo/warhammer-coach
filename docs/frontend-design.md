# UI design

Look, words and accessibility rules: the [`ui-design`](../.agents/skills/ui-design/SKILL.md) skill.

## Layout
```
UI/
  src/api/         Axios client, queries, types generated from the API
  src/app/         createApp, preferences, page stories, integration tests
  src/components/  reusable parts, each with stories
  src/features/    battlefield, enemies, home, lessons, player, stratagems, training, units
  src/mocks/       MSW handlers and data, shared by dev, tests and Storybook
  src/i18n/        every text of the app, once per language
  src/routes/      URL to page, nothing else
```

## Choices
| Need | Choice | Why |
| :--- | :--- | :--- |
| Server data | TanStack Query | Caching and refetching |
| A running drill | Redux Toolkit | A state machine with clear steps, easy to test and later to replay |
| A lesson | `useState` in `LessonPlayer`, saved with `PUT /api/lessons/{id}/place` | Moves, picks and rolls are saved in the API so the player can resume later |
| Device preferences, language included | Zustand | Two lines, saved in the browser |
| Two languages | Typed objects in `src/i18n` | A missing text does not compile, and values are typed. A library adds nothing for two languages |
| Forms | TanStack Form + Zod, instead of Formik | Zod is the validator, TanStack Form the form; typed together |
| HTTP | Axios | |
| Styling | Tailwind 4 with our own tokens only | Off-palette colors do not compile |
| Lint and format | Biome | One fast tool, quick enough to run after every edit |
| TypeScript | 5.9.3, pinned | |

`isMissing` in `src/api/client.ts` catches a 404 on a unit, lesson or enemy army page. `Missing` says what is gone and offers only a link back. Other failures show `Notice` with a retry button.

`/list` opens `ListPage`. After saving or forgetting a list, it invalidates the army list, army, unit, plan, lessons and stratagems queries; active queries are fetched again.

`/detachments` opens `DetachmentsPage`. It reuses `AbilityCard` and `StratagemItem`; a stratagem without a note is a `PrintedStratagem`, in English.

`/battlefield` opens `BattlefieldPage`. The chosen opponent is local state. The maps are pictures of the API, loaded late; when one fails, a sentence takes its place.

The routes and how a player moves between them: [architecture.md](architecture.md#how-a-player-moves-through-the-app).

`/plan` opens `PlanPage`. Its TanStack `planQuery` fetches `GET /api/army/plan`. It shows the jobs and checks, links each unit to its guide, and offers a retry on failure. An unknown job has no job badge.

## Language
It starts as the first language of the browser that the app speaks. Settings changes it at once, on this device. `LanguageSync` then sets `<html lang>` and fetches the texts of the API again; Axios sends the language with every request.

## A lesson step
The API sends the whole lesson with its dice already rolled. The page shows one part after another, always in this order. Parts that a step does not have are skipped.

```mermaid
stateDiagram-v2
  [*] --> reading: text, picture, numbers, table
  reading --> answered: help (optional), pick
  answered --> rolled: roll
  rolled --> [*]: next step
```

The API sends `atMost` in the lesson and in `halfway` in the lesson list. It is `null` for every lesson except [Play one turn](decisions/play-turn.md).
`LessonPlayer` uses `atMost` for "Step 3 of at most 13" and as the progress bar total. The home page uses the same counter format.
On the last step, `LessonPlayer` shows the real total and fills the bar. With `null`, the count is exact from the start, as in "Step 3 of 9".

A step may name a `picture`, drawn by `TableSketch` (our own drawings). An unknown picture is left out. A question may carry `help`; `HelpBox` shows it between the question and the answers before the player picks. The table marks the line that counts only after the answer, or it would give it away. Going back shows the answers again.

A step may have no roll. A roll may have no number to reach: its `target` is `null`, so `DiceTray` shows the dice without hit or miss marks.

A step may carry a `strip`, drawn by `TableStrip` above the title. Until the player has answered and rolled, the page shows the strip of the step before, or the drawing would give the result away.

`SmallWindow` is a native `<dialog>`: at the bottom on a phone, in the middle on a wide screen. It opens by tap, click or Enter, and closing it returns the focus. A window never opens a second one: inside it, `Words` unfolds in place. `ExampleSums` writes an example as a sum in words.

`Threat` shows move and charge reach. `Arrival` shows positions near and far from an enemy. `PileIn` shows models moving toward an enemy.

While a lesson is in progress, `LessonPage` saves the place (`step`, `picks`, `rolled` and dice `seed`) on each move. Reloading the lesson rolls the same dice from that seed. Finishing or starting over forgets the place and brings new dice. `RuleRef` opens a core rule section from `GET /api/rules/{section}` when clicked (English only).

## Drill states
```mermaid
stateDiagram-v2
  [*] --> loading
  loading --> asking
  loading --> failed: no cards from the API
  failed --> loading: try again
  asking --> checking: pick
  checking --> revealed
  checking --> asking: not saved, pick again
  revealed --> asking: next card
  revealed --> finished: last card
  finished --> loading: train again
```

## Tests
```mermaid
flowchart LR
  unit[Unit<br/>reducers, schemas] --> flow[Integration<br/>flows with MSW] --> story[Stories<br/>real browser, accessibility] --> e2e[End to end, own repo<br/>real API and database, both languages]
```
