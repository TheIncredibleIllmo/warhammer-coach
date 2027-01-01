# Guided turn: "Play one turn"

The player plays one whole turn with their own units, in order, and sees what each rule means for them.
Planned 2026-12-30. The turn without choices is built since 2027-01-01, see [play one turn](../decisions/play-turn.md) and [the table strip](../decisions/table-strip.md). Choices are not built yet.

| Page | What |
| :--- | :--- |
| [workflows.md](workflows.md) | What the player does, and how we build it |
| [agents.md](agents.md) | Who does what, and the one new role |
| [tasks.md](tasks.md) | The tasks, in order |
| [test-plan.md](test-plan.md) | How we know it works |

## Why
The lessons teach one phase at a time. A beginner still does not see how a turn hangs together: what the
movement did to the shooting, and whether the charge was worth it.

## What already exists and is reused
Steps with a question, help, the reason ("why"), the rule section, dice rolled by the API, drawings, and a
saved place. The first slice needs no new screen.

## Slices
1. **The turn as a lesson** (`play-turn`): command, movement, shooting, charge, fight, who holds the objective.
   One fixed situation, built from the player's own units. API only.
2. **The table strip:** one line from your side to theirs that shows where both units and the objective are,
   in inches, on every step. A contract change: API, then UI.
3. **Choices that matter:** your pick changes the next steps. Needs its own design first: today a lesson is
   built from the seed alone, and the saved place depends on that.

## Decisions
- Code computes every distance, roll and answer. No language model, no cloud service.
- The dice are random but saved with the place. A failed charge is part of the lesson, not an error.
- No mission scoring in slice 1: only who holds the objective (section 14.02).
- No new rule is taught before it is in [`../rules-check.md`](../rules-check.md).
- English and Spanish from the first task.
