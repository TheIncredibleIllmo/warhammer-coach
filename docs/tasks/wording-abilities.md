---
role: translator
level: 2
edit: API/src/Api/Features/Armies/KeywordLibrary.cs, API/src/Api/Features/Armies/KeywordExamples.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/tests/Api.UnitTests/KeywordExampleTests.cs, API/tests/Api.UnitTests/UnitGuideTests.cs
read: docs/wording.md, docs/spanish.md, API/src/Api/Features/Armies/GetUnit.cs
verify: tools/wording.py API/src/Api/Features/Armies/KeywordLibrary.cs API/src/Api/Features/Armies/KeywordExamples.cs API/src/Api/Features/Armies/UnitGuide.cs && cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
The page of a unit explains each ability, and a new player does not understand it. This is the text the owner complained about most.

Read `docs/wording.md` first: it is the specification. Then read **every** text of the files in `edit:`, aloud, as somebody who never played, and rewrite each one that is not clear at once. Many pass the checker and are still hard to read: they are the real work. Leave a text that is already easy.

Must not change:
- The rule itself: every number, condition, limit, "may" or "must", `{placeholder}`, section number, key and id. If you think a rule is wrong, leave it and say so at the end.
- Code outside the texts, the order of answers, and the number of steps, rows and dice.
- Both languages say the same. The Spanish is Mexican Spanish, written fresh, not word for word.
- An answer option has at most 40 characters. Titles stay short.
- Names printed in the English books, and the letters such as BS or AP.

For these files:
- Each explanation follows the order of `docs/wording.md`: what it is good for, when, what to do, what happens. Two or three short sentences.
- The number of an ability comes in as `x`, and may be "2", "D3", "4+", "4+ against psychic attacks" or `6"`. Every sentence must read well with the values that ability can have.
- `KeywordExamples`: a note under a dice stays 2 to 4 words.
- A test that pins an old text gets the new one ("1 die" becomes "1 dice"). Change nothing else in a test. These texts are pinned elsewhere, so keep them word for word: "You may roll a failed wound roll again.", "Puedes volver a tirar una tirada para herir fallada.", "Normal wound", "Herida normal", "No wound", "No hiere", "1 mortal wound", "1 herida mortal".
At the end, list up to ten of your changes as before and after, and every text you were not sure about.
