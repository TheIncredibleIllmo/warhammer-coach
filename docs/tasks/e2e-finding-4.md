---
role: tester
level: 2
edit: e2e/tests/lesson.spec.ts, e2e/tests/words.ts
read: UI/src/features/home/HomePage.tsx, UI/src/features/home/LessonRow.tsx
verify: cd e2e && npm run check && ! grep -q "goOn" tests/words.ts tests/lesson.spec.ts && [ $(grep -c "goto('/lesson/shoot')" tests/lesson.spec.ts) -eq 1 ]
---
A finding from the review. The test "a lesson goes on where the player stopped, also after a reload" returns to the home page, sees the saved step, and then opens the lesson by its address. So nobody tests the way a player really goes back: by pressing the lesson on the home page.

Press the row of that lesson on the home page instead of the second `page.goto('/lesson/shoot')`, and check that the lesson opens at the fourth step before the test starts it over. Find the row by what the player reads: it is the link in the list that shows the fourth step.

The button "Continue lesson" at the top of the home page is only there for a lesson that was never finished. The tests share one player who has finished them all, so it cannot be tested here. Remove the unused text `goOn` from `words.ts`.

Do not run the end-to-end tests yourself: another agent works in the UI folder. Claude Code runs them afterwards.
