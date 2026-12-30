# UI design

Look, words and accessibility rules: the [`ui-design`](../.agents/skills/ui-design/SKILL.md) skill.

## Layout
```
UI/
  src/api/         Axios client, queries, types generated from the API
  src/app/         createApp, preferences, page stories, integration tests
  src/components/  reusable parts, each with stories
  src/features/    home, lessons, training, stratagems, player
  src/mocks/       MSW handlers and data, shared by dev, tests and Storybook
  src/i18n/        every text of the app, once per language
  src/routes/      URL to page, nothing else
```

## Choices
| Need | Choice | Why |
| :--- | :--- | :--- |
| Server data | TanStack Query | Caching and refetching |
| A running drill | Redux Toolkit | A state machine with clear steps, easy to test and later to replay |
| A lesson | `useState` in `LessonPlayer` | Nothing outside the lesson needs it, and the API is only told at the end |
| Device preferences, language included | Zustand | Two lines, saved in the browser |
| Two languages | Typed objects in `src/i18n` | A missing text does not compile, and values are typed. A library adds nothing for two languages |
| Forms | TanStack Form + Zod, instead of Formik | Zod is the validator, TanStack Form the form; typed together |
| HTTP | Axios | |
| Styling | Tailwind 4 with our own tokens only | Off-palette colors do not compile |
| Lint and format | Biome | One fast tool, quick enough to run after every edit |
| TypeScript | 5.9.3, pinned | `openapi-typescript` does not work with 7 yet |

## Language
It starts as the first language of the browser that the app speaks. Settings changes it at once, on this device. `LanguageSync` then sets `<html lang>` and fetches the texts of the API again; Axios sends the language with every request.

## A lesson step
The API sends the whole lesson with its dice already rolled. The page shows one part after another, always in this order. Parts that a step does not have are skipped.

```mermaid
stateDiagram-v2
  [*] --> reading: text, numbers, table
  reading --> answered: pick
  answered --> rolled: roll
  rolled --> [*]: next step
```

The table marks the line that counts only after the answer, or it would give it away. Going back shows the answers again. Every fetch of a lesson brings new dice, so `lessonQuery` never refetches on its own.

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
