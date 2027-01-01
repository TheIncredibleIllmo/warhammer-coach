---
role: translator
level: 2
edit: API/src/Api/Features/Training/Decks/MoveDeck.cs, API/src/Api/Features/Training/Decks/TurnDeck.cs, API/src/Api/Features/Training/Decks/FightDeck.cs, API/src/Api/Features/Training/Decks/ChargeDeck.cs, API/src/Api/Features/Training/Decks/OpeningDeck.cs, API/src/Api/Features/Training/Decks/StratagemDeck.cs, API/src/Api/Features/Training/Decks/ControlDeck.cs, API/src/Api/Features/Training/Decks/WoundDeck.cs, API/src/Api/Features/Training/Decks/HitDeck.cs, API/src/Api/Features/Training/Decks/SaveDeck.cs, API/src/Api/Features/Training/Skill.cs, API/src/Api/Features/Stratagems/Stratagem.cs, API/src/Api/Features/Armies/ArmyPlan.cs
read: docs/wording.md, docs/spanish.md, API/src/Api/Features/Training/AnswerCard.cs
verify: tools/wording.py API/src/Api/Features/Training/Decks/MoveDeck.cs API/src/Api/Features/Training/Decks/TurnDeck.cs API/src/Api/Features/Training/Decks/FightDeck.cs API/src/Api/Features/Training/Decks/ChargeDeck.cs API/src/Api/Features/Training/Decks/OpeningDeck.cs API/src/Api/Features/Training/Decks/StratagemDeck.cs API/src/Api/Features/Training/Decks/ControlDeck.cs API/src/Api/Features/Training/Decks/WoundDeck.cs API/src/Api/Features/Training/Decks/HitDeck.cs API/src/Api/Features/Training/Decks/SaveDeck.cs API/src/Api/Features/Training/Skill.cs API/src/Api/Features/Stratagems/Stratagem.cs API/src/Api/Features/Armies/ArmyPlan.cs && cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
Cards repeat what a lesson showed, the stratagem page says when to spend a Command Point, and the plan page says what each unit is for.

Read `docs/wording.md` first: it is the specification. Then read **every** text of the files in `edit:`, aloud, as somebody who never played, and rewrite each one that is not clear at once. Many pass the checker and are still hard to read: they are the real work. Leave a text that is already easy.

Must not change:
- The rule itself: every number, condition, limit, "may" or "must", `{placeholder}`, section number, key and id. If you think a rule is wrong, leave it and say so at the end.
- Code outside the texts, the order of answers, and the number of steps, rows and dice.
- Both languages say the same. The Spanish is Mexican Spanish, written fresh, not word for word.
- An answer option has at most 40 characters. Titles stay short.
- Names printed in the English books, and the letters such as BS or AP.

For these files:
- A question is one situation and one question. `Why` says the rule in one or two short sentences, so that a player who was wrong now understands it.
- Keep word for word, because tests use them: the names of the skills, "Nobody", "Opponent", "Your unit", "Tu unidad", "Your best unit rolls too low for its charge", "Tu mejor unidad saca muy poco en su carga".
At the end, list up to ten of your changes as before and after, and every text you were not sure about.
