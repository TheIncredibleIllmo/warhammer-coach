---
role: implementer
edit: UI/src/features/lessons/LessonPage.tsx, UI/src/features/lessons/LessonPlayer.tsx, UI/src/features/lessons/LessonPlayer.stories.tsx, UI/src/features/home/HomePage.tsx, UI/src/features/home/LessonRow.tsx
read: UI/src/app/app.test.tsx, UI/src/api/client.ts, UI/src/api/queries.ts, UI/src/i18n/en.ts, UI/src/mocks/handlers.ts, .agents/skills/ui-feature/SKILL.md, .agents/skills/ui-design/SKILL.md
verify: cd UI && npm run -s check && npx vitest run --project unit -t "lesson|place" && npx vitest run --project storybook src/features/lessons
---
A lesson that is left in the middle must go on where the player stopped. Today `LessonPlayer` keeps the step, the picks and the rolls in `useState`, so a reload loses them. The API now stores them: `lesson.place` says where to start, `api.savePlace` saves it, `api.forgetPlace` starts over. Client, texts and mocks exist. Do not change a test outside the stories, a text or a mock.

`LessonPlayer`
- Starts from `lesson.place`. Its state is one `Place`: `picks` are positions in `ask.options`, -1 where nothing was picked, `rolled` are step numbers. Keep these numbers in the state and turn a pick into its words only when it is shown.
- New prop `onMove(place)`: called with the whole new place after a pick, a roll, "Next step" and "Back", never while it mounts.
- The seed is passed on unchanged.

`LessonPage`
- Saves with a mutation on every `onMove`, for the units in `lesson.choice` when there is one. Saves run one after the other and never overtake each other or `finishLesson`, because a late save would bring a finished lesson back: give both mutations the same `scope: { id: 'lesson' }`.
- The player never waits for a save. When the last one failed, show `Notice` with `placeNotSaved`; it goes away with the next save that works.
- After a save the list of lessons is out of date: invalidate `lessonsQuery`.
- When the lesson started past its first step, or with something picked or rolled, show a quiet button `startOver` below the player. It calls `forgetPlace`, then loads the lesson again.

`HomePage`, `LessonRow`
- `lesson.halfway` is `{ step, steps }` or null. On the big card the button says `goOn` instead of `start`, with `halfway(step, steps)` as a soft line above it.
- In a row that is halfway, the side text is `halfway(step, steps)`, also for a lesson that was finished once.

Stories: give `LessonPlayer` the new prop with `fn()`, and add one story, `HalfWay`, that starts at the second step of `shootLesson` with a test that "Back" shows the earlier answer.
