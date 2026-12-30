---
role: tester
level: 2
edit: e2e/tests/list.spec.ts, e2e/tests/words.ts, e2e/tests/layout.spec.ts
read: e2e/tests/lesson.spec.ts, e2e/AGENTS.md, UI/src/features/units/ListPage.tsx, UI/src/features/units/ListForm.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts
verify: cd e2e && npm run check && npx playwright test --list | grep -c "list.spec.ts" | grep -qx "4" && grep -q "'/list'" tests/layout.spec.ts
---
Test the page `/list` on the real app, in both languages. The app under test has an empty database and no rules folder, so it knows the datasheets of no pasted unit and starts with the practice army. Do not start the app yourself.

`words.ts` gets the texts the tests need, in English and Spanish, exactly as in the i18n files.

`list.spec.ts` has exactly 2 tests:
1. A pasted list is understood and survives a reload. Open `/units`, follow the link to change the list, see the source "practice army". Paste a list with invented names in the format below, press the button. The page shows the name, "190 of 1000 points", both units, "no datasheet yet" twice, and that the lessons still use the practice army. Reload: still there. Then stop using the list: the first press only asks, the second one brings the practice army back.
2. A text that is no list is refused: paste "Dear diary", press the button. The message of the API appears, the text is still in the field, and the source is still the practice army.

```
Tea time (190 Points)

Incursion (1,000 Points)

Test Boss (110 Points)
  • 1x Test Gun

Test Squad (80 Points)
  • 5x Test Gun
```

There is one player for all tests, so each test starts by deleting a saved list: `await request.delete('/api/army/list')`, also after the last one. `layout.spec.ts`: add `'/list'` to `pages`.
