# Decision: play one turn

Product owner: the orchestrator, 2027-01-01. It builds slice 1 of the [guided turn](../guided-turn/README.md), after [opponents](opponents.md).

## Why
The lessons teach one phase at a time. A beginner does not see how a turn hangs together: what a move did to the shooting, and whether the charge was worth it.

## What the player gets
A lesson `play-turn`, after "Your first turn". Three units are on the table: your holder takes an objective and shoots, your fighter moves up and charges, and one enemy unit stands in front of the middle objective. It is another enemy each time.

## The steps
At most 13, in the order of a real turn. One new thing for each step. Changed after the teacher's review.

| # | Phase | What happens | Question |
| :-: | :--- | :--- | :--- |
| 1 | - | The table: who stands where, in inches. The plan: hold the near objective, and clear the way to the middle one. One line for the Command phase: you both gain 1 Command Point | - |
| 2 | Movement | The holder reaches the near objective with a normal move, and can still shoot as usual | Normal move or advance? |
| 3 | Movement | The fighter moves as far as it can toward the enemy | How far away is the enemy now? |
| 4 | Shooting | The holder shoots: weapons × attacks = dice, then hit. Each model removed now cannot hit back later | - |
| 5-6 | Shooting | Wound, then save. The save step ends with one line: failed saves, models removed, models left | - |
| 7 | Charge | The distance, and how many times out of 100 it works. The lesson always tries it, and says so | Will this charge usually work? |
| 8 | Charge | Two dice | - |
| 9-11 | Fight | The fighter hits, wounds, and they save, as in shooting | - |
| 12 | Fight | The enemy hits back, as a small table with the number each roll needed. Or nobody is left, and the fighter steps onto the middle objective | - |
| 13 | End of turn | Who holds the two objectives, and the turn in one table with what decided it | Who controls the middle objective? |

Step 1 says: "Each phase sets up the next: move to get close, shoot to weaken, charge to fight." / "Cada fase prepara la siguiente: mueve para acercarte, dispara para debilitar, carga para combatir."
The last step says it again with the numbers of this turn, in its own version for a failed charge and for an enemy that is gone.

## Decisions
| Question | Decision | Reason |
| :--- | :--- | :--- |
| Who shoots, who charges | The holder shoots from its objective, the fighter charges. Each has its own distance from step 1 | At three quarters of the range of a rifle a unit is too far away to charge |
| Questions inside the attacks | None, only dice | The attack lessons already ask them. Here the player sees the whole |
| Weapons | Only ones with a printed number of attacks and damage, when the unit has one | Two rolls fewer, so the turn stays short |
| Where the enemy stands | In the open, just in front of the middle objective | Inside terrain it would have cover, which this lesson does not teach |
| Distance of the shot | Three quarters of the range of the weapon | Farther than half range, so Rapid Fire and Melta do not count |
| Losses | The enemy keeps them: what the shooting removed cannot fight, also a hurt model stays hurt | This is the point of the lesson |
| The enemy falls to the shooting | No charge and no fight. The turn goes on to the objectives | |
| The charge fails | What that means, and no fight | It is part of the game, not an error |
| The enemy falls in the fight | Nobody hits back, and your fighter steps onto the objective | Consolidation, 12.08 |
| Who the enemy is | Infantry of an enemy army, no character, chosen with the dice of the lesson | Another enemy each time keeps it fresh |
| How big the enemy is | What earlier rounds left of the squad: about as many models as both attacks remove on average, at least two. Step 1 says "left of 20" | Against a full squad the plan worked in 1 of 100 turns. Now it is about 1 in 3 |
| The walk to the objective | 2 or 3 inches less than the full move | The models at the back must get inside too |
| Dice | Real ones, never repeated until something works | The attack lessons repeat. A turn must be allowed to go wrong |
| The step counter | "Step 3 of at most 13", on the home page too. Only the last step shows the real number | "Step 7 of 9" told the player that the charge fails, before the roll |

## Done when
- [x] The phases come in order, and never more than 13 steps, for every army and every roll.
- [x] Every number in a later step follows from an earlier one: models left, distance left, totals.
- [x] No fight after a failed charge, no charge after the enemy is gone, no hitting back by nobody.
- [x] The same seed gives the same turn, and a saved place goes on.
- [x] English and Mexican Spanish have the same steps, dice and answers.
- [ ] A first-time player understands each step without outside help (`play-tester`).

Ticked by tests over hundreds of turns. The last one: `teacher` and `rules-checker` found about 20 points, and a play-test found 5 more. All of those are fixed since 2027-01-01. A second play-test that day, 9 turns, found those 5 solved and 4 new serious points: numbers of a fight that did not add up, and a cover drawing that showed the wrong thing. They are fixed too, but nobody has play-tested them again, so the last box stays open.

## Known and left for later
- From the second play-test: "Assault", "battle-shock" and "Command Point" are used before they are explained. Nothing says why the unit that charges does not shoot first. The ticks on the table strip (6" each) have no explanation. The charge drawing uses circles for a unit that is a square on the strip.
- Abilities of the player's own units are not counted, and step 1 says so.
