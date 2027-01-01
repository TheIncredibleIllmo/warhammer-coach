# Decision: improve the list

Product owner: the orchestrator, 2027-01-01. Roadmap item "Improve the list".

## Why
The player owns these units and has points left. A beginner does not know that a unit may carry other weapons, what that costs, or whether it is worth it.

## What the player gets
On "Your list", a section "Ideas for your list" right under the units: at most five weapon swaps. Each one says what to change, what it costs, and how the damage changes against three kinds of enemy.

## Decisions
| Question | Decision | Reason |
| :--- | :--- | :--- |
| Which swaps | Only what the datasheet allows, for units in the list | The player can do it with the models they have, or a small change |
| New units | Not yet | Nobody has given us the points of units that are not in the list |
| Price | From `*points.md`. Not in there: "Look up the price in the official app" | A price is never guessed |
| Too expensive | Left out | It is not a choice |
| How many of a weapon | As many as the free points pay for, and never more than the unit carries. One when the price is not known | |
| What is compared | The average damage of the weapons that change, with everything in range | The rest of the unit stays the same |
| Against whom | A crowd of light soldiers, an armored squad, a big vehicle: the same three as on the unit page | |
| A swap that is better at one thing and worse at another | Shown, and both are said | This is the real lesson: no weapon is best at everything |
| A swap that is better at nothing | Left out | |
| Shooting for fighting | Left out | They happen in different phases, so the numbers do not compare |
| Rules the average leaves out (Rapid Fire, Melta) | Named under the swap | Else the numbers would look exact |
| A weapon that works once in a battle, or can hurt its own unit | A warning in words | The average of one turn hides both |
| Several ideas at once | The page says that each fits on its own, not all together | They would spend the same points twice |
| A printed rule the code cannot read | Left out | No advice is better than a wrong one |
| The practice army | No section | Its units are invented |

## Done when
- [x] No swap that the datasheet forbids, and none that the free points cannot pay.
- [x] Every number can be worked out again from the datasheet.
- [x] A missing price says so and never shows a number.
- [x] Both languages say the same.
- [x] A list that is full, or without prices, or with unknown units still opens.

Ticked by tests with invented units, by working out two of the real swaps by hand, and by looking at the page on a phone in English and on a desktop in Spanish. No separate `acceptance` check was made.

## Known and left for later
- A tiny difference, such as 2.2 to 2.1, is called "worse" just like a big one.
