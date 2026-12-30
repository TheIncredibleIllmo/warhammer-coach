---
role: documenter
level: 2
edit: docs/architecture.md, docs/backend-design.md, docs/frontend-design.md, docs/product.md
read: API/src/Api/Features/Lessons/Place.cs, API/src/Api/Features/Lessons/SavePlace.cs, API/src/Api/Data/LessonPlace.cs, API/src/Api/Features/Rules/RuleBook.cs, API/src/Api/Features/Armies/GetUnit.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/ArmyNotes.cs, UI/src/features/lessons/LessonPage.tsx, UI/src/components/RuleRef.tsx, UI/src/components/TableSketch.tsx
verify: python3 -c "import re; r=lambda f: open('docs/'+f+'.md').read(); b,f,p,a=map(r,('backend-design','frontend-design','product','architecture')); need=[('/api/lessons/{id}/place',b),('/api/rules/{section}',b),('/api/army/units/{id}',b),('LessonPlace',b),('units',f),('TableSketch',f),('abilities',p),('Units',p)]; m=[n for n,t in need if n not in t]; bad=[x for x,t in [('the API is only told at the end',f),('Every fetch of a lesson brings new dice',f)] if x in t]; print('Missing',m,'Outdated',bad); raise SystemExit(bool(m or bad))"
---
The app gained four things. Bring the four design pages up to date. Change only what is no longer true or missing. Each fact stands in one page.

1. **Place in a lesson.** The API keeps the step, the answers and the seed of the dice for each lesson, and for the units on stage. `PUT` and `DELETE /api/lessons/{id}/place`. `GetLesson` rolls the same dice again from the seed. Finishing or starting over forgets the place. A place that no longer fits the lesson is ignored.
2. **Read a rule.** `GET /api/rules/{section}` reads one section from the player's own text files, each time it is asked. Nothing is stored. English only.
3. **Unit guide.** `GET /api/army/units/{id}`: stats, abilities, weapons in words, and the average damage against four typical targets, worked out in code. What the average leaves out is named. The page is the tab Units.
4. **Help and drawings.** A question may carry `help`: it says how to find the answer and never gives it away. A step may name a `picture`; `TableSketch` draws it. All drawings are our own.

Where:
- `backend-design.md`: the table of endpoints, the data drawing (`LessonPlace`), and a line where a decision is new.
- `frontend-design.md`: features list, the row about a lesson in "Choices", and the part "A lesson step" (help stands between question and answers; what is said about new dice and saving is outdated).
- `product.md`: a teaching rule for help, the units page, and the key `abilities` of `army-notes.json` (name of an ability on the datasheet, then our plain words).
- `architecture.md`: only if something there is no longer true.

Take field names from the code you were given. No text from a rulebook.
