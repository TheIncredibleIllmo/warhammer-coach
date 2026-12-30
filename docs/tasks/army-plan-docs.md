---
role: documenter
level: 2
edit: docs/product.md, docs/backend-design.md, docs/frontend-design.md, docs/roadmap.md
read: API/src/Api/Features/Armies/ArmyPlan.cs, API/src/Api/Features/Armies/GetPlan.cs, UI/src/features/units/PlanPage.tsx, UI/src/components/TableSketch.tsx
verify: grep -q "/army/plan" docs/backend-design.md && grep -q "/plan" docs/frontend-design.md && grep -q "/plan" docs/product.md && git diff --check -- docs
---
The page `/plan` now shows how to play the player's list, and the lessons have three more own drawings. Bring the four documents up to date, in the style they have. Describe only what the code does today. Short sentences, about 40 new lines at most.

- `product.md`: each unit gets one main job with a reason in numbers and advice, and four questions say whether the list is ready. Computed in code from the datasheets, never by a language model. The numbers are averages, with everything in range.
- `backend-design.md`: the endpoint, the order in which jobs are given, and the limits behind the four checks (they are our own rule of thumb, not rules of the game).
- `frontend-design.md`: the route `/plan`, its query, and the three new drawings: Threat, Arrival, PileIn.
- `roadmap.md`: "How to play this list" is done, and so are the drawings for reserves and pile-in. Still open there: ruins and sight; which stratagems fit which unit; what to do in each round. The next big step is improving the list, which needs the points of the codex units.
