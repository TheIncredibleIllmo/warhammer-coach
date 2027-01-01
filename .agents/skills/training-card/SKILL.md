---
name: training-card
description: Add or correct lessons, training cards, decks, skills or stratagems in the coach. Use for any change to what the player is taught.
---

# Lessons and training cards

Read "How we teach" in `docs/product.md` first. In `API/src/Api/Features/`: lessons are in `Lessons/Content/`, cards in `Training/Decks/`, stratagems in `Stratagems/Stratagem.cs`.

1. Find the rule in `docs/rules-check.md`. If it is not there, check it with `wh40k-rules` and add it, before you write anything. Never use memory: older editions differ.
2. Numbers are computed by a `Needed` or `Winner` function with a boundary test in `DeckTests.cs`. Only judgement calls are written by hand.
3. Write the question and the reason in our own words, as in `docs/wording.md`, and run `tools/wording.py` on the file. One idea per card. Never paste rulebook text.
4. Write each text twice, `T("English", "español")`, with the words of `docs/spanish.md`. The right answer stands at the same place in both, and an option has at most 40 characters.
5. Give the section number in `Rule`, or the name of the source, so the player can look it up.
6. Keep keys stable, and never translate one: a changed key forgets the player's progress on that card.
7. New skill: add it to `Skill.All` in learning order, with its lesson and a `Help` text, and its deck to `CardLibrary`. The UI needs no change.
8. New lesson: add it to `Lesson.All`. Each step teaches one thing: read, look, decide, roll, meaning. The answer must be visible in the step. `LessonTests` plays every lesson with 200 dice seeds.
9. Take units from the `Scene`, never by name: another player has another army.

A language model may suggest lessons and cards. It never decides the right answer.
