---
name: ui-component
description: Create or change a reusable React component with its Storybook stories. Use for anything in UI/src/components.
---

# UI component

Pattern: `UI/src/components/AnswerOption.tsx` and `AnswerOption.stories.tsx`.

1. Read `ui-design`.
2. Write the story file first: one story per state (default, disabled, empty, error, long text).
3. Write the component: a named function, typed `Props`, at most 3 parameters per function, no data fetching.
4. Texts come from `useTexts()`.
5. Add `Story.test(...)` for each behaviour. Find elements by role and name.
6. In `UI/`: `npm run check` and `npx vitest run --project storybook src/components/<Name>.stories.tsx`.

- Stories use `preview.meta({ component })` and `meta.story({ args })`. Import `preview` with a relative path.
- An accessibility violation fails the story. Fix the component; never switch the rule off.
- Look for an existing component first: Button, AnswerList, FactList, Figure, DieFace, ProgressBar, CoachTip, RuleRef, Field, Notice.
