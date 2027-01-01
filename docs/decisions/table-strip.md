# Decision: the table strip

Product owner: the orchestrator, 2027-01-01. Slice 2 of the [guided turn](../guided-turn/README.md), for the lesson [play one turn](play-turn.md).

## Why
The lesson says "13 inches to the enemy, you move 5, 8 are left". A beginner has to hold that picture in their head. The app should show it.

## What the player gets
On every step of "Play one turn", one drawing between the unit cards and the text: the table from the side of the player (left) to the side of the enemy (right), to scale. It shows both objectives, both of the player's units and the enemy, where they stand **after** what the step tells. One measured line, with its inches, shows the distance the step is about.

## Decisions
| Question | Decision | Reason |
| :--- | :--- | :--- |
| One line or a map | One line: only distances count in this lesson | A map asks where to go, and that is another lesson |
| Who works out the places | The API, in inches. The app only draws | Numbers come from code |
| A step with a question or a roll | Until the player has answered and rolled, the API sends the places of the step before, with the distance this step is about. Then the mark moves | The drawing must not give an answer or a result away, and the move is the reward |
| A model that moved | A faint mark where it stood, and its path | The move is what the step is about |
| The two objectives | The middle one has a second diamond inside | In the legend they looked the same |
| The legend | Every mark on the strip is in it, also the faint and the crossed-out ones | Nobody knew what they meant |
| The enemy is gone | Its mark stays, faint, with a cross | The player sees what the shots did |
| Without seeing it | The same facts as one sentence for screen readers | |
| Room on a phone | With three units on stage, the cards show only the count and the lit numbers | The step must be visible on arrival |
| Colors | The ones of the unit cards, and a shape for each side | Color never carries meaning alone |

## Done when
- [x] Every step of the lesson has a strip, for every army and every roll. Other lessons have none and look as before.
- [x] The places agree with the numbers in the steps: distance to the objective, to the enemy, what is left after the move.
- [x] No answer and no roll is given away by the drawing.
- [x] It fits a phone of 390 px, and no label covers another one.
- [x] A screen reader says who stands where, in English and Mexican Spanish.

Ticked by tests, and by looking at some steps on a phone in English and on a desktop in Spanish. No separate `acceptance` check was made.
