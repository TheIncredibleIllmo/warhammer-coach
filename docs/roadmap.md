# Roadmap

## Done
- Agent setup: rulebook, skills, hooks, task runner
- API: 148 cards in 10 skills, spaced repetition, progress, player settings
- UI: learning path, drills, settings, Storybook, all test levels
- One command to run it all
- Rules check: everything we teach, checked against text, printed page and the official online version
- Twelve guided lessons with the player's own units. They replaced the dice duel, which asked for a guess and explained nothing
- Stratagems page: which to learn first, when to use them, and which units can
- The player's list, pasted in the app or read from a local file, and local datasheets
- English and Spanish, everywhere
- Five repos, each with its pipeline and a merge gate
- Token control: cheapest model first, budgets, a measured ledger
- A lesson remembers where the player stopped. Help with every question, the rule itself on request, first drawings
- Units page: weapons and abilities in plain words, average damage, what can be swapped
- [How to play this list](product.md#how-to-play-this-list): jobs and four checks
- Own drawings for threat, reserves and pile-in
- Agents side by side: Antigravity, Codex and Gemma, one lane per repo
- [The library](library.md): every rules text in one private place, read by the app and the tools
- [Your detachments](product.md#your-detachments) and [your battlefield](product.md#your-battlefield)

## Next, in order
- **Related rules.** Links from an explanation to the sections behind it, found once by a local model and stored in the library. Ships when 16 of 20 hand-picked pairs are right.
- **Scanner.** A console command that turns a scan into checked texts. Viable: on 23 clean cards the Mac's text recognition read almost every word, but lost some single numbers, so a person has to look at numbers.
0. **Play one turn.** The [guided turn](guided-turn/README.md), planned and next.
1. **Improve the list.** Swaps within the points, with the reason in numbers. Needs the points of the codex units.
2. **More drawings.** Ruins and sight. Always our own, never official art.
3. **More list advice.** Who protects whom, which stratagems fit which unit, and what to do in each round.
4. **Every weapon in the attack lesson.** Rolled attacks and damage, Devastating Wounds and Lethal Hits are done. The [remaining weapons](rules-check.md#not-taught-and-why) have no lesson yet; the picker says why.
5. **Leaders in the attack lesson.** A character that joined a squad, with its abilities.
6. **Play a turn with choices.** Slices 2 and 3 of the guided turn.
7. **Ask a rule.** Local search plus Ollama, always showing the source section.
8. **Full 1000-point match.** Five guided rounds. The graduation game.
9. **Beside the table.** A cheat sheet, phase checklist and trackers for real games.

## Later
- Hosting. The pipelines stop at a package: it costs money and needs accounts first
- 2000 points and Combat Patrol: see `product.md`
- Phase 2: accounts and permissions, before anything leaves this computer
