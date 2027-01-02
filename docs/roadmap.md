# Roadmap

## Done
- Agent setup: rulebook, skills, hooks, task runner
- API: 148 cards in 10 skills, spaced repetition, progress, player settings
- UI: learning path, drills, settings, Storybook, all test levels
- One command to run it all
- Rules check: everything we teach, checked against text, printed page and the official online version
- Thirteen guided lessons with the player's own units. They replaced the dice duel, which asked for a guess and explained nothing
- Stratagems page: which to learn first, when to use them, and which units can
- The player's list, pasted in the app or read from a local file, and local datasheets
- English and Spanish, everywhere
- Five repos, each with its pipeline and a merge gate
- Token control: cheapest model first, budgets, a measured ledger
- A lesson remembers where the player stopped. Help with every question, the rule itself on request, first drawings
- Units page: weapons and abilities in plain words, [what each weapon is good against](decisions/clear-weapons.md), words to know in a small window, what can be swapped
- [How to play this list](product.md#how-to-play-this-list): jobs and four checks
- Own drawings for threat, reserves and pile-in
- Agents side by side: Antigravity, Codex and Gemma, one lane per repo
- [The library](library.md): every rules text in one private place, read by the app and the tools
- [Your detachments](product.md#your-detachments) and [your battlefield](product.md#your-battlefield), with "territory" explained
- Clearer review instructions: the reviewer opens every file, dull ones too
- Private dev tunnel to show the app on a phone (`tools/tunnel.sh`)
- [Know your enemy](product.md#know-your-enemy): four enemy armies, who answers each unit, and enemy units as targets in the attack lessons
- [Play one turn](decisions/play-turn.md), with the [table drawn to scale](decisions/table-strip.md): slice 1 of the [guided turn](guided-turn/README.md) and its drawing
- [Scanner](library.md#scan-a-card): a photo becomes a draft, read twice, and a person checks every number
- [Ideas for your list](decisions/improve-list.md): weapon swaps within the free points, with the reason in numbers
- Drawings for walls and for hiding in a ruin
- Visual extractor: a local screen for the extractor scripts, in the extractor repo under `visual/` (merged 2027-01-01)

## Next, in order
1. **One way to count damage.** The plan, the enemy pages and the list ideas still use an average that can count lost damage. They move to `UsualDamage`.
2. **New units for the list.** Needs the points of the codex units: photos of them, read with the scanner.
3. **More list advice.** Who protects whom, which stratagems fit which unit, and what to do in each round.
4. **Every weapon in the attack lesson.** Rolled attacks and damage, Devastating Wounds and Lethal Hits are done. The [remaining weapons](rules-check.md#not-taught-and-why) have no lesson yet; the picker says why.
5. **Leaders in the attack lesson.** A character that joined a squad, with its abilities.
6. **Play a turn with choices.** The rest of the [guided turn](guided-turn/README.md): the player decides who moves, shoots and charges.
7. **Ask a rule.** Local search plus Ollama, always showing the source section.
8. **Full 1000-point match.** Five guided rounds. The graduation game.
9. **Beside the table.** A cheat sheet, phase checklist and trackers for real games.

## Tried, not shipped
- **Related rules.** Links from an explanation to the sections behind it, found by a local model. Best case: 6 of 20 hand-picked pairs in the top three, 16 needed. Kept on the extractor branch `claude/related`; do not retry without a new method.

## Later
- Hosting. The pipelines stop at a package: it costs money and needs accounts first
- 2000 points and Combat Patrol: see `product.md`
- Phase 2: accounts and permissions, before anything leaves this computer
