---
role: implementer
level: 1
tool: gemma
edit: UI/src/components/HelpBox.stories.tsx
read: docs/wording.md
verify: cd UI && ! grep -n "on the die" src/components/HelpBox.stories.tsx && npx biome check src/components/HelpBox.stories.tsx && npx vitest run --project storybook src/components/HelpBox.stories.tsx
---
The app always says "dice", also for one. Make two edits in `HelpBox.stories.tsx`, both the same:

Replace `Look at the number on the die.` with `Look at the number on the dice.`

It stands once in the story `Help` and once in its test. Change nothing else.
