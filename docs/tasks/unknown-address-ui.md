---
role: implementer
level: 2
edit: UI/src/api/client.ts, UI/src/features/units/UnitPage.tsx, UI/src/features/lessons/LessonPage.tsx, UI/src/features/enemies/EnemyPage.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/app/unknown.test.tsx
read: UI/src/app/enemies.test.tsx, UI/src/components/Notice.tsx, UI/src/mocks/handlers.ts
verify: cd UI && test -f src/app/unknown.test.tsx && npx biome check src && npx tsc --noEmit && npx vitest run --project unit
repeat: cd UI && npx vitest run --project unit src/app/unknown.test.tsx
---
A player who changed their list may open an old address, such as `/units/iron-walker`, and the API answers 404. The page then says that the server isn't answering and to tap Try again. That is not true, and trying again never helps. `EnemyPage.tsx` already does it right.

1. `client.ts`: add `isMissing(error: unknown): boolean`, true only for an axios error with the status 404. `EnemyPage` uses it instead of its own check.
2. `UnitPage` and `LessonPage`: when the error is missing, show a `Notice` with the text below, without a button to try again, and below it a link back, in the same form as in `EnemyPage`. Every other failure stays as it is.
   - unit: new text `units.unitMissing`, link `units.all` to `/units`
   - lesson: new text `lesson.missing`, link `lesson.all` to `/`

   | Text | English | Spanish |
   | :--- | :--- | :--- |
   | `unitMissing` | This unit is not in your army. Go back and pick one from the list. | Esta unidad no está en tu ejército. Vuelve y elige una de la lista. |
   | `missing` | Your army can’t play this lesson. Go back and pick one from the list. | Tu ejército no puede jugar esta lección. Vuelve y elige una de la lista. |

3. New file `unknown.test.tsx`, built like `enemies.test.tsx`. For `/units/nobody` and for `/lesson/nobody`: the text is shown, the link back goes to the right address, and there is no button to try again. For `/units/iron-walker` with a failing server (`failing`): the old text and the button are still there.

Write the link once, as a small component, only if all three pages use it.
