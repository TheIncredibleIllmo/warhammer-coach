---
role: documenter
level: 2
edit: docs/product.md, docs/backend-design.md, docs/frontend-design.md, docs/roadmap.md
read: API/src/Api/Features/Armies/ArmySource.cs, API/src/Api/Features/Armies/ArmyFolder.cs, API/src/Api/Features/Armies/GetArmyList.cs, API/src/Api/Features/Armies/SaveArmyList.cs, API/src/Api/Data/SavedList.cs, UI/src/features/units/ListPage.tsx
verify: grep -q "/army/list" docs/backend-design.md && grep -q "SavedLists\|SavedList" docs/backend-design.md && grep -q "/list" docs/frontend-design.md && [ $(git diff --numstat -- docs/product.md docs/backend-design.md docs/frontend-design.md docs/roadmap.md | awk '{s+=$1} END {print s}') -le 60 ]
---
The player can now paste their own army list on the page `/list`. Bring the four documents up to date. Describe only what the code does today. Short sentences, no new headings unless a document has none that fits, at most 60 new lines in total.

- `product.md`: what the player can do and what they see: the units we know, "No datasheet yet", and when the lessons still use the practice army. The list stays on their computer.
- `backend-design.md`: the three endpoints on `/api/army/list`, the table, and the order: pasted list, list file, practice army. Everything that needs the army asks `ArmySource`. A unit guide also opens for a known unit of a list with too few known units. If the document has a diagram of the tables or the slices, add it there.
- `frontend-design.md`: the route `/list`, and which queries are fetched again after a change.
- `roadmap.md`: loading a list is done. Still open, in this order: show how to play that list, then suggest improvements, which needs the points of the codex units.
