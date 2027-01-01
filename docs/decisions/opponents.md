# Decision: opponents

Product owner: the orchestrator, 2027-01-01. Checked by the roles `teacher` (before and after building), `rules-checker` and `acceptance`.

## Why
The player trains against their own units. A real match has somebody else on the other side, and the first question at the table is "What are those, and what do I do about them?"

## What the player gets
1. **Know your enemy** (`/enemies`): a few typical armies, each with one sentence on how it plays.
2. **One enemy army** (`/enemies/<id>`): for each unit one thing to watch out for, and which unit of the player's own list does the most damage to it on average.
3. **Attack a real enemy:** the shooting and fighting lessons offer these units as targets, beside the player's own.

## Decisions
| Question | Decision | Reason |
| :--- | :--- | :--- |
| Which armies | Orks, Necrons, Chaos Space Marines, Tyranids | A crowd in combat, units that get back up, a mirror of the player's army, and monsters |
| Where the texts live | `opponents/<faction>/` in the private library | The reader of the player's army never looks there |
| Source | Fan site, 11th edition pages, marked `unverified` | No official file could be read. The page tells the player |
| Which equipment | What the datasheet gives a unit by default | No invented choices |
| Who decides the answer | Code, with the average damage that the unit pages use | Never a language model |
| What the answer is called | "Most damage on average", never "best" | The average leaves out abilities, also those of the player's own weapons |
| An own weapon with an ability left out | The card says that the unit can do even more. When the runner-up has one, does at least half as much damage, and the ability can work on this enemy, both units are shown. The name of the ability is on the unit page: in capitals it read like an error | An anti-tank weapon could rank too low against a tank |
| Who may be the answer | Everybody but characters, with the job from `/plan` beside the name | Two pages must not give opposite advice |
| How damage is said | "on average, X removes 4 of this enemy's 10 wounds", with all its guns or in combat, with everything in range | A share means nothing at the table. It only sorts |
| Watch out | One sentence: character, big machine, long range, fast, crowd, elite, in this order | One new idea per card |
| Abilities of enemy units | Said once on top of the page, names folded with the numbers | An average that quietly ignores them would mislead |
| From reading to practice | "Try it with <weapon>" opens the lesson with both units chosen | Hidden when the lesson cannot show the weapon |
| Without library texts | One invented practice opponent | The app and its tests work for everybody |

## Not now
- Enemies that attack back. That belongs to "Play one turn".
- Choosing the enemy's list or equipment.

## Done when
- [x] `/enemies` lists every readable army of the library, and the practice opponent when there is none.
- [x] Each enemy unit shows one thing to watch out for, and the player's unit with the most average damage, its job and the wounds it takes. All other numbers and the enemy's weapons are folded.
- [x] "Try it with <weapon>" opens the lesson with both units, and is missing when the lesson cannot show that weapon.
- [x] The page says that the enemy's special abilities are not counted and that the numbers come from a fan site.
- [x] Both attack lessons can be played against an enemy unit, and the place is kept when the player leaves and comes back.
- [x] No enemy unit ever appears in the player's own army, also with a pasted list.
- [x] Everything works in English and Mexican Spanish, and fits a phone of 390 px.
- [x] No datasheet text is in any repo.

Accepted by the role `acceptance` on 2027-01-01. The missing link for a weapon without a lesson is proven by tests only: no real weapon is in that case today.
