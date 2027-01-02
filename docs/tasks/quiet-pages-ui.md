---
role: implementer
level: 2
edit: UI/src/features/battlefield/BattlefieldPage.tsx, UI/src/app/App.stories.tsx, UI/src/features/training/PracticePage.tsx, UI/src/features/player/PlayerPage.tsx, UI/src/features/player/FormatList.tsx, UI/src/features/player/FormatList.stories.tsx, UI/src/features/player/PlayerForm.stories.tsx, UI/src/app/app.test.tsx, UI/src/app/pages.stories.tsx, UI/src/app/rules-pages.stories.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
read: UI/src/features/player/PlayerForm.tsx, .agents/skills/ui-design/SKILL.md, docs/spanish.md
verify: cd UI && grep -q "Cards per practice round" src/i18n/en.ts && grep -q "You can skip these in your first games" src/i18n/en.ts && ! grep -rq Callsign src/features src/i18n && npm run -s check && npm run -s test:unit && npx vitest run --project storybook src/features/player src/features/battlefield src/app
---
Two pages show a beginner things they do not need yet. Make them quiet.

1. **Battlefield:** put all secondary missions into one `<details>`, closed at first. Its summary is the title that is there now. Inside, first the sentence "You can skip these in your first games." (Spanish: "Puedes saltártelas en tus primeras partidas."), then the note and the list as they are.
2. **Settings, match sizes:** `FormatList` shows only formats with `playable`. They are information, not a choice: no accent border, a plain `border-line` box. When others exist, one line under the list: "More sizes come later." ("Más adelante habrá otros tamaños."). Delete texts that nobody uses any more.
3. **Words in the settings:** "Callsign" becomes "Your name" ("Tu nombre"), "Cards per drill" becomes "Cards per practice round" ("Tarjetas por ronda de práctica"), also in the error messages of these fields. Keep the names of the keys and of the API fields.
4. **Practice page:** the line that shows points "of 1000" says "practice points" ("puntos de práctica"), so nobody reads it as army points.

Tests: the missions are closed at first and open by click; a size that is not playable is not shown. Change tests that name the old words, and do not weaken what they check. Change nothing outside these files.
