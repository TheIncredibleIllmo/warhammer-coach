---
role: tester
level: 2
edit: e2e/tests/dice.spec.ts, e2e/tests/words.ts
read: e2e/tests/lesson.spec.ts, e2e/tests/plan.spec.ts, UI/src/features/lessons/AttackPicker.tsx, UI/src/features/lessons/LessonPlayer.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts, API/src/Api/Features/Lessons/AttackSteps.cs, API/tests/Api.UnitTests/RolledAttacksTests.cs
verify: cd e2e && npm run check && [ $(grep -c "^test(" tests/dice.spec.ts) -eq 1 ]
---
Write one end-to-end test in `e2e/tests/dice.spec.ts`: a player picks a weapon whose number of attacks is rolled, and the lesson teaches it.

1. Start without a saved place, the way `lesson.spec.ts` does it.
2. Open `/lesson/shoot`, open the picker, choose Iron Walker, its weapon Fire Spout and the target Line Squad, and start.
3. Go on until the step about the number of attacks. Roll. The tray shows one die, says how many attacks there are, and does not speak of a number the player needs.
4. Go to the next step, "Count your dice". Answer with the number the die showed. The lesson says that it is right.
5. On these two steps nothing is left in English when the language is Spanish.
6. Leave no saved place behind.

- Find everything by role and by what the player reads. New words go into `words.ts`, in both languages, exactly as the app shows them. Look them up in the files above, do not guess.
- The dice are different every time: read the number from the page.
- No fixed waiting times.

Do not run the end-to-end tests or `tools/stack.sh`: other agents work in the API and the UI. Claude Code runs them afterwards.
