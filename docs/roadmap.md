# Roadmap

## Done
- Agent setup: rulebook, skills, hooks, Gemma runner
- API: 72 cards in 5 skills, spaced repetition, progress, player settings
- UI: home, drill, debrief, settings, Storybook, all test levels
- One command to run it all

## Next, in order
1. **Dice duel.** Predict how many wounds an attack does, then roll it. Teaches the whole attack sequence. Exact odds computed in code.
2. **Import my units.** Read the local datasheets into PostgreSQL, so drills use the owner's real units. The files carry `CHECK` marks where a photo was hard to read: the player confirms those first.
3. **Play a turn.** A guided turn on a small table: move, shoot, charge, fight, score.
4. **Stratagem timing.** When to spend command points.
5. **Ask a rule.** Local search plus Ollama, always showing the source section.
6. **Build 1000 points.** Army list with limits and a cheat sheet by phase.
7. **Full 1000-point match.** Five guided rounds. The graduation game.
8. **Beside the table.** Phase checklist and trackers for real games.

## Later
- 2000 points and Combat Patrol: see `product.md`
- Phase 2: accounts and permissions, before anything leaves this computer
