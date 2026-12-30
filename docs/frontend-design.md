# UI design

Look, words and accessibility rules: the [`ui-design`](../.agents/skills/ui-design/SKILL.md) skill.

## Layout
```
UI/
  src/api/         Axios client, queries, types generated from the API
  src/app/         createApp, preferences, page stories, integration tests
  src/components/  reusable parts, each with stories
  src/features/    home, training, player
  src/mocks/       MSW handlers and data, shared by dev, tests and Storybook
  src/routes/      URL to page, nothing else
  e2e/             Playwright on the real stack
```

## Choices
| Need | Choice | Why |
| :--- | :--- | :--- |
| Server data | TanStack Query | Caching and refetching |
| A running drill | Redux Toolkit | A state machine with clear steps, easy to test and later to replay |
| Device preferences | Zustand | Two lines, saved in the browser |
| Forms | TanStack Form + Zod, instead of Formik | Zod is the validator, TanStack Form the form; typed together |
| HTTP | Axios | |
| Styling | Tailwind 4 with our own tokens only | Off-palette colours do not compile |
| Lint and format | Biome | One fast tool, quick enough to run after every edit |
| TypeScript | 5.9.3, pinned | `openapi-typescript` does not work with 7 yet |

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
  unit[Unit<br/>reducers, schemas] --> flow[Integration<br/>flows with MSW] --> story[Stories<br/>real browser, accessibility] --> e2e[End to end<br/>real API and database]
```
