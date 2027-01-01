---
role: implementer
level: 2
edit: UI/src/features/units/AbilityCard.tsx, UI/src/features/units/AbilityCard.stories.tsx, UI/src/features/units/UnitPage.tsx, UI/src/components/ExampleDice.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/features/units/UnitPage.tsx, UI/src/app/app.test.tsx, UI/src/mocks/lessons.ts, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npm run -s test:unit && npx vitest run --project storybook src/features/units src/components/Example src/components/DistanceLine src/app/pages
---
The page of a unit gets one section that explains every ability with a small example, for somebody who has never played. The API sends it as `explained` (types `Explained` and `Example` in `api/schema.d.ts`; mock: `walkerGuide`).

1. `AbilityCard({ ability })`: name as `h3`; under it "On: Twin Cannon" when `weapons` is not empty; `means`; then the example in a calm box of its own with the label "Example", its `text`, and its picture: `ExampleDice`, `ExampleBars` or `DistanceLine`. Last, folded, "As printed on the datasheet" with `text` (`lang="en"`, line breaks kept), and `RuleRef` when there is a `rule`. Without `means`, show `text` open with the note `units.noPlain`, as the page does now.
2. `UnitPage`: replace the section "Its abilities" with "What its abilities do", from `data.explained`, abilities of the unit first and those of weapons under a small heading "On its weapons". One column on a phone, readable at 320 px. The section stays away when the list is empty.
3. Stories for: dice, bars, distance, no example, no plain words. Tests in the stories check what a player sees, and that color is never the only sign.
4. If `ExampleDice.tsx` is missing, build it from its stories file.
5. Texts in `en.ts` and `es.ts` (Latin America, "tú").

Take the words from the page as it is now where they fit. I will look at the page at 320 and 1280 px.
