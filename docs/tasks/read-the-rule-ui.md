---
role: implementer
edit: UI/src/components/RuleRef.tsx, UI/src/components/RuleRef.stories.tsx, UI/src/components/HelpBox.tsx, UI/src/components/HelpBox.stories.tsx, UI/src/features/lessons/LessonStep.tsx, UI/src/components/TableSketch.tsx, UI/src/components/TableSketch.stories.tsx
read: UI/src/api/queries.ts, UI/src/i18n/en.ts, UI/src/features/training/DrillPage.tsx, UI/src/components/Figure.tsx, UI/src/components/CoachTip.stories.tsx, .agents/skills/ui-component/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project storybook src/components src/features/lessons
---
A lesson asks questions but only names a section of the rules. Add help before the answer, the rule itself on request, and small drawings of the table. Texts, queries and mocks exist. Do not change a text or a mock.

`HelpBox({ help })`: a `details` with the summary `lesson.help` and the text, styled like the help in `DrillPage`. `LessonStep` shows it between the question and the answers while the question is open and `ask.help` exists. It is gone once the player has answered.

`RuleRef({ rule })`: other sources stay one line of text. A section such as "05.04" becomes a `details`: the summary is the text it shows today, followed by `rule.read`. It fetches with `ruleQuery` only once it is open. Inside: loading, failure (`rule.failed`, a plain paragraph and no alert, because the rulebook may simply not be there), or the title and the paragraphs. A paragraph that starts with a mark such as ▪ or ▫ is indented. In Spanish, `rule.onlyEnglish` stands above the paragraphs, and the paragraphs have `lang="en"`.

`TableSketch({ picture })`: our own flat drawings in one SVG each, `viewBox="0 0 320 180"`, full width up to `max-w-md`, `role="img"` with the `label` of `picture` in the texts. The table is a `panel` box with a thin `line` border. A model is a circle of radius 8. Yours are filled `bright`; enemies are outlined `soft` with a dashed line, so shape says it without color. Words are 13 px, `soft`, and never overlap a drawing or each other, also in Spanish. Colors only from the tokens. Nothing moves.
- `Deployment`: a band at the bottom (`yours`) and one at the top (`theirs`), five small diamonds for objectives: one in the center, two left and right in the middle, one near each band. One of them has the word `objective`.
- `Coherency`: four models of yours close together with thin lines between neighbors and the word `good`; a fifth far to the right with a dashed line, a small ✕ and the word `bad`.
- `Engagement`: one model of yours with a dashed `accent` ring around it, one enemy partly inside the ring, the word `ring` below.
- `Objective`: a square terrain area with a diamond in its center, two models inside with a ✓ and `counts`, one outside with a ✕ and `not`.
- `Cover`: your model at the left, two enemies at the right, one above the other. A straight thin line to each. The lower line crosses a ruin, drawn as an L of thick walls. Words `open`, `cover`, `ruin`.
- `Charge`: your three models at the left, three enemies at the right, a line with arrow ends between them in `accent`, and the word `distance` under it with two small dice above it (reuse `DieFace` only if it nests cleanly in an SVG).
`LessonStep` shows it below the text when the step has a `picture`.

Stories: `HelpBox` one, `RuleRef` add a test that opens the section and finds a paragraph of the mock rule, and one for a section that is missing ("99.99"). `TableSketch` one for each picture, and one in Spanish for `Charge`.
