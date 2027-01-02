# Decision: clear weapons

Product owner: the orchestrator, 2027-01-01. From the owner's first round of bugs, and a scan of every page by `teacher` and `ux-validator`.

## Why
A beginner opens a unit and cannot use what stands there. Words are not explained, bars show numbers without saying what they count, each weapon ability stands on the page twice, and the average damage answers no question the player has. Some of it was wrong: more wounds than the target has.

## What the player gets
- A weapon card that answers one question: **what should I shoot, or fight, with this?**
- Weapon abilities as buttons on the weapon. A tap opens a small window with the meaning, a worked example and the rule.
- **Words to know:** a word such as "combat doctrine", "mortal wounds" or "D3" opens the same small window.

## Decisions
| Question | Decision | Reason |
| :--- | :--- | :--- |
| How do explanations open | A small window: at the bottom on a phone, in the middle on a wide screen. By tap, click or Enter. Never by hover alone | A phone has no hover. An open text in place would push the weapon's numbers away |
| A window inside a window | Never. Inside it, words and the rule unfold in place | |
| Where do weapon abilities stand | Only on the weapon | Twice looks like two rules |
| Bars | Gone, everywhere | They showed a number without saying what it counts |
| Example for Blast, Cleave, Torrent | A sum in words: "5 enemy models: 3 attacks + 1 from BLAST = 4 dice" | The player sees where each number comes from |
| The number in the name | The text says "That is the 1 in the name" | It looked like another value |
| Damage | "Usually removes 3 of 5 models". Big targets: "9 of 12 wounds" | Models leave the table, not averages |
| "Usually" | The most that happens in at least half of all cases. Code works out the chance of every result | An average of 13.9 on 10 wounds is nonsense |
| How damage is given out | One attack after another, the hurt model first. What is left over after a model is removed is lost | Core rules 05 and 06.02 |
| Nothing, usually | The line adds "With luck: 5 of 12", the most that happens in at least one of six cases | One big shot at a vehicle misses more often than not, and is still the right weapon |
| Strong, fair, weak | At least half of the target usually goes, at least a quarter, less. "No use" only when luck does not help either | A word is faster to read than a number |
| Best target | The largest average part of the target, never more than it has | The same for all four targets |
| Which mode | One line for each target: "A crowd of light soldiers: use Infernus" | Three cards with a best target each did not say which mode to pick |
| Who the targets are | Once, above the weapons | The same four lines under every weapon made the page twice as long |
| T, SV, W of the target | One line under the name, in words | Not needed to choose |
| Several modes of one weapon | One card, "pick one mode each time" | Three cards looked like three weapons |
| Words of the army, such as the doctrines | In the library's `army-notes.json`, key `words` | They come from the owner's codex |
| Damaged | "Subtract 1 from the hit rolls of its attacks" | Official online rules v1.7, section 24.39. The book in the library ends before it |
| Long pages | Enemy units, optional missions and enhancements start closed | One thing at a time. The library does not say which character may carry an enhancement, so all of them start closed |

## Done when
- [x] Strategic Acumen opens all three doctrines, in both languages.
- [x] No weapon ability stands twice on a unit page.
- [x] No number on a unit page is without a word that says what it counts, and whose models are meant.
- [x] No weapon removes more than the target has.
- [x] A weapon with modes is one card.
- [x] The small window works by touch, mouse and keyboard, and closing it returns to the same place.
- [x] `teacher` and `ux-validator` looked at the new screens.

## Known and left for later
- The plan, the enemy pages and the list ideas still use the old average, which can count lost damage. They need the same calculation.
- The first roll of a dice comes late, in the fourth lesson.
- Close and far for Rapid Fire and Melta in the answer.
- "SUSTAINED HITS 2: NON-MONSTER/VEHICLE" on a button is a riddle. Better: "SUSTAINED HITS 2 (not against monsters or vehicles)".
- Melta and Rapid Fire are not in the answer, only named under it. So a melta weapon may point at a squad although it is for vehicles up close.
- At 320 px the Spanish tabs at the bottom nearly touch.
- The rest of the codex is English on the Spanish page.
