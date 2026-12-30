---
role: documenter
level: 2
edit: docs/roadmap.md, docs/rules-check.md, docs/backend-design.md, docs/frontend-design.md
read: API/src/Api/Features/Armies/Odds.cs, API/src/Api/Features/Armies/RolledNumber.cs, API/src/Api/Features/Lessons/Attack.cs, API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Armies/DatasheetReader.cs, docs/roadmap.md, docs/rules-check.md
verify: git diff --quiet HEAD -- docs/roadmap.md && exit 1; git diff --quiet HEAD -- docs/rules-check.md && exit 1; grep -q "Odds" docs/backend-design.md && ! grep -q "cannot show them correctly yet" docs/rules-check.md && python3 -m unittest tools/test_agent_hook.py
---
The attack lesson now teaches weapons it had to skip before. Bring the docs up to date. Read the code, and describe only what it does.

- Built: rolled attacks, rolled damage, Lethal Hits, Devastating Wounds.
- Still without a lesson: a weapon with both Lethal Hits and Devastating Wounds (the player has to choose), limited abilities such as "DEVASTATING WOUNDS: INFANTRY", and every ability the reader does not know. The picker names the reason.

1. `docs/roadmap.md`, item 4: say what is done and what is left.
2. `docs/rules-check.md`: correct the row about these weapons. Name the rule sections the code uses: 01.05, 05.04, 24.10, 24.23. Quote no rules text.
3. `docs/backend-design.md`: where the average comes from (`Odds.Through`, one formula for lessons and unit pages), and how rolled numbers are read and thrown.
4. `docs/frontend-design.md`: a roll can have no number to reach (`target` is `null`), a step can have no roll at all, and an unknown drawing or job is left out, not a crash.

Short and plain English. Change only the lines that are about this. No new files.
