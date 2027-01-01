---
role: translator
level: 2
edit: UI/src/i18n/en.ts, UI/src/i18n/es.ts, UI/src/app/app.test.tsx, UI/src/features/units/AbilityCard.stories.tsx, UI/src/features/lessons/LessonStep.stories.tsx, UI/src/mocks/lessons.ts, e2e/tests/words.ts
read: docs/wording.md, docs/spanish.md
verify: ! grep -n "API" UI/src/i18n/en.ts UI/src/i18n/es.ts | grep -v "/\*\*" && tools/wording.py UI/src/i18n/en.ts UI/src/i18n/es.ts && cd UI && npm run -s check && npm test && cd ../e2e && npm run -s check
---
These are the texts the app itself writes: intros, notes, empty pages, errors, buttons.

Read `docs/wording.md` first: it is the specification. Then read **every** text of the files in `edit:`, aloud, as somebody who never played, and rewrite each one that is not clear at once. Many pass the checker and are still hard to read: they are the real work. Leave a text that is already easy.

Must not change:
- The rule itself: every number, condition, limit, "may" or "must", `{placeholder}`, section number, key and id. If you think a rule is wrong, leave it and say so at the end.
- Code outside the texts, the order of answers, and the number of steps, rows and dice.
- Both languages say the same. The Spanish is Mexican Spanish, written fresh, not word for word.
- An answer option has at most 40 characters. Titles stay short.
- Names printed in the English books, and the letters such as BS or AP.

For these files:
- Work on the sentences. Buttons, page titles, labels and menu words are short already and dozens of tests use them: keep them, unless one is really unclear.
- "Check that the API is running" means nothing to a player: say instead that the app's server is not answering, and what to do. Use the same words everywhere. The check fails while "API" stands in a text.
- On the battlefield page nobody explains two words of the secondary missions. Add to `secondariesNote`, short, that Fixed and Tactical are two ways to play these missions with different points, and that the mission deck explains both. Also say there that a home objective is the one on your own side of the table.
- Words such as "datasheet", "enhancement", "deployment zone" or "XP" get a few words of explanation where a page shows them first, if there is room.
- Mind the phone: a text on a button or in a row does not get longer.
- In `mocks/lessons.ts` only replace "die" with "dice" where it means the cube in our own explanations, and change the tests and stories that look for these texts. The line that starts with "▪" imitates a printed page and stays.
- A test that looks for an old text gets the new one, in `words.ts` in both languages. Change nothing else in a test.
At the end, list up to ten of your changes as before and after, and every text you were not sure about.
