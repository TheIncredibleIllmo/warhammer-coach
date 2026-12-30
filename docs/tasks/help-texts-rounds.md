---
role: translator
edit: API/src/Api/Features/Lessons/Content/SetupLesson.cs, API/src/Api/Features/Lessons/Content/TurnLesson.cs, API/src/Api/Features/Lessons/Content/CommandLesson.cs, API/src/Api/Features/Lessons/Content/MoveLesson.cs, API/src/Api/Features/Lessons/Content/ObjectiveLesson.cs, API/src/Api/Features/Lessons/Content/StratagemLesson.cs
read: API/src/Api/Features/Lessons/Step.cs, API/tests/Api.UnitTests/HelpTests.cs, docs/spanish.md
verify: cd API && dotnet build && (dotnet test --project tests/Api.UnitTests --filter-class "*HelpTests" --filter-class "*LessonTests" --filter-class "*LanguageTests" 2>&1 > ../.gemma/help-texts-rounds.log; ! grep -E "^failed .*\"(setup|turn|command|move|objective|stratagems)\"" ../.gemma/help-texts-rounds.log)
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

Drawings: set `Picture` on these steps: "Set up the table" `Picture.Deployment`, "Do not get stuck" `Picture.Engagement`, "Stay together" `Picture.Coherency`, "End in cover" `Picture.Cover`, "What is an objective?" `Picture.Objective`.

The tests for the lessons setup or turn or command or move or objective or stratagems must pass. Tests of other lessons may still fail: leave them.
