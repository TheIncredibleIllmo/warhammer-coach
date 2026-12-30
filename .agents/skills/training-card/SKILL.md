---
name: training-card
description: Add or correct training cards, decks or skills in the coach. Use for any change to what the player is taught.
---

# Training cards

Decks: `API/src/Api/Features/Training/Decks/`. Product rules: `docs/product.md`.

1. Check the rule in the local rulebook with `wh40k-rules`, or by reading `~/Downloads/40k-core-rules-text`. Never use memory: older editions differ.
2. Numbers are computed by a `Needed` or `Winner` function with a boundary test in `DeckTests.cs`. Only judgement calls are written by hand, in `TurnDeck`.
3. Write the question and the reason in our own words. One idea per card. Never paste rulebook text.
4. Give the section number in `Rule` so the player can look it up.
5. Keep keys stable: a changed key forgets the player's progress on that card.
6. New skill: add it to `Skill.All` in learning order, and its deck to `CardLibrary`. The UI needs no change.

A language model may suggest cards. It never decides the right answer.
