---
role: tester
level: 2
edit: e2e/tests/plan.spec.ts, e2e/tests/words.ts, e2e/tests/layout.spec.ts
read: e2e/tests/list.spec.ts, e2e/AGENTS.md, UI/src/features/units/PlanPage.tsx, UI/src/i18n/en.ts, UI/src/i18n/es.ts, API/src/Api/Features/Armies/GetPlan.cs, API/src/Api/Features/Armies/PracticeArmy.cs
verify: cd e2e && npm run check && npx playwright test --list | grep -c "plan.spec.ts" | grep -qx "2" && grep -q "'/plan'" tests/layout.spec.ts
---
Test the page `/plan` on the real app, in both languages. The app under test has an empty database and no rules folder, so it plays with the practice army: five invented units. Do not start the app yourself.

`words.ts` gets the texts the test needs, exactly as in the i18n files. `plan.spec.ts` has exactly 1 test: open `/units`, follow the link to the plan, see that it is the practice army, one job for each of the five units by name, and four answers to "is your list ready?", each marked with the word for ready or for watch out. In Spanish no English word such as "the", "your", "with" may be on the page: see how `lesson.spec.ts` checks that. Then follow the link of one unit to its page. `layout.spec.ts`: add `'/plan'` to `pages`.

Check structure and names, not the advice itself: its words may change.
