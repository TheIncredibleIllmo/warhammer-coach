---
role: translator
edit: API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Lessons/Content/CombatLessons.cs, API/src/Api/Features/Lessons/Content/FirstTurnLesson.cs, API/src/Api/Features/Lessons/Content/UnitLesson.cs
read: API/src/Api/Features/Lessons/Step.cs, API/tests/Api.UnitTests/HelpTests.cs, docs/spanish.md
verify: cd API && dotnet build && (dotnet test --project tests/Api.UnitTests --filter-class "*HelpTests" --filter-class "*LessonTests" --filter-class "*LanguageTests" 2>&1 > ../.gemma/help-texts-combat.log; ! grep -E "^failed .*\"(shoot|charge|fight|first-turn|unit)\"" ../.gemma/help-texts-combat.log)
---
Beginners told us that a question only names a section of the rules. So every question of a lesson gets a help text that the player can open before answering.

For every `Ask = new(...)` in your files add `{ Help = T("English", "español") }` after its closing parenthesis. Change nothing else.

What a help text says
- How to work it out: which number to look at and where it stands, what to compare, or which line of the table above fits. If nothing is counted, a question the player can ask themselves, or why the rule exists.
- Never the answer, and nothing that leaves only one option. Do not repeat `Why`.
- Only what the step, its table or its `Why` already say about the rules. Never add a rule from memory: this is the 11th edition and it differs from the ones you know.
- One to three short sentences, 30 to 260 characters in both languages, for somebody who has never played. Explain a game word instead of using a new one.
- Use the units and numbers of the step when they are at hand (`$"..."`), without doing the last sum for the player.
- Spanish: Latin America, "tú", words from `docs/spanish.md`.

A good one, for "How many dice do you roll?": "One weapon rolls as many dice as its Attacks (A). Take the number of weapons times that number. If there is a line for Blast, add it to the Attacks first."
A bad one: "10 weapons with 2 Attacks make 20 dice." It gives the answer away.

Drawings: set `Picture = Picture.Charge` on the step "What must you roll?" of the charge lesson.

The tests for the lessons shoot or charge or fight or first-turn or unit must pass. Tests of other lessons may still fail: leave them.
