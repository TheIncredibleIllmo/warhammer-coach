# Test plan

| Level | What it proves |
| :--- | :--- |
| Rules | Every sentence, number and help text against the local rules text (`rules-checker`) |
| API unit | See the list below |
| UI (Vitest, stories) | Steps render, dice and questions work, the place is restored |
| End to end | A whole turn in English and in Spanish, no English left on the Spanish page, fits 390 px |
| Play-test | A first-time player understands each step without outside help |
| Owner | The owner plays one turn and says what was unclear |

## API unit tests
- The phases come in order: command, movement, shooting, charge, fight, objective.
- The same seed gives the same steps and dice. A saved place resumes.
- Every answer is one of its options, and follows from numbers on the screen.
- `help` never contains the answer.
- English and Spanish have the same steps, answers and dice.
- A failed charge leads to no fight step. A wiped-out target leads to no charge.
- Works with the practice army and with a pasted list of two units.

Tests that need one result set the seed. New test files run five times.

## Manual
Never press "Finish lesson" on the owner's running app.
