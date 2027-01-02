# Product rules

**Goal:** one new player learns to play a full 1000-point match and enjoys learning it.

## The loop
```mermaid
flowchart LR
  path[Learning path] --> lesson[Lesson, one step at a time]
  lesson --> cards[Cards on the same subject]
  cards -->|missed| lesson
  cards --> path
  path --> table[Stratagems page, beside a real game]
```

## How we teach
The player has never held the dice, and the game is hard enough to overwhelm them. The app turns the hard parts into easy ones: it guides, it is fun, and it shows more than it tells. How to write for that: [`wording.md`](wording.md).

1. **Lesson first, cards later.** A lesson explains. A card only repeats what a lesson has shown, and links back to it.
2. **Every step has the same order:** read, look at the numbers, decide, roll, see what it means.
3. **Show the units.** Both sides stand on screen with their own numbers, and the number in question is lit.
4. **Never ask for a guess.** The player can work out every answer from what is on the screen.
5. **One roll at a time:** hit, then wound, then save, then damage. Say who rolls and why.
6. **Use the player's own army.** See [The player's army](#the-players-army).
7. **Two languages, one lesson.** English and Spanish have the same steps, answers and dice.
8. **Rules first.** Nothing is taught before it is in [`rules-check.md`](rules-check.md).
9. **Help shows how, never what.** A question may carry `help` that says how to find the answer without giving it away.

## Lessons, in learning order
Meet your unit, before the battle, how a turn works, command, movement, shooting, charge, fight, objectives, first stratagems, your army, your first turn, play one turn. "Your army" only appears when the player has army notes.

The first time through a lesson earns 50 XP, a repeat 10. Shooting and fighting can be played again with any units of the army.

"Play one turn" puts the phases together: two of the player's units against another enemy each time, with real dice. A charge may fail. A strip shows the table to scale on every step. Why it works this way: [play one turn](decisions/play-turn.md) and [the table strip](decisions/table-strip.md).
You see "at most 13" until the last step shows how many steps your turn took.

## Rules for cards
1. **Mastery is points.** All cards together are worth the match size (1000). The first right answer on a card already earns 40% of its share.
2. **Misses come back.** Spaced repetition decides what to ask.

   | Box | Next time | Share earned |
   | :-: | :--- | :-: |
   | 0 | now | 0% |
   | 1 | 10 minutes | 40% |
   | 2 | 1 day | 60% |
   | 3 | 3 days | 75% |
   | 4 | 7 days | 90% |
   | 5 | 21 days | 100% |

   Right moves a card up one box. Wrong sends it to box 0, so the army shrinks a little.
3. **Order of a drill:** cards that are due, most missed first; then new cards; then the rest.
4. **Trying is never punished.** Right earns 10 XP plus the streak (up to 10). Wrong earns 2.
5. **Every answer explains itself** in our own words and names the rulebook section or other source.
6. **Code decides the answer.** A language model may explain or suggest, never judge.

## Skills, in learning order
Turn flow, movement, hit rolls, wound rolls, save rolls, charging, fighting, objectives, stratagems, first turn. 148 cards today. New cards make each card worth fewer points, so the total can drop a little when cards are added. No answers are lost.

## Units page
The tab **Units** explains each unit of the player's army: stats, abilities and weapons in plain words. Each weapon answers one question: what should I shoot, or fight, with this? For four typical targets (a crowd of light soldiers, an armored squad, a squad in heavy armor, a big vehicle) it says what one turn usually removes, such as "3 of 5 models", and if that is strong, fair or weak. "Usually" is the most that happens in at least half of all cases, worked out in code from the chance of every result. When that is nothing, the line adds what happens with luck, about one time in six. Abilities it does not count are named with the weapon.

A weapon ability is a button on its weapon. It opens a small window with the meaning, a worked example and the rule. A weapon with several modes is one card. "Words to know" opens the same window for a word such as "mortal wounds" or a doctrine of the army. Why: [clear weapons](decisions/clear-weapons.md).

## Your detachments
`/detachments` explains what the detachments of the list do: the rule in our words with an example, enhancements with points, and stratagems with the units that can use them. The rest of the codex is folded, as printed. A cost that the photo cut off is marked, never guessed.

## Your battlefield
`/battlefield` asks what the opponent plays. Then it shows the mission, how it scores with an example, the three possible tables, and how many moves each unit needs from the home objective to the middle. Code computes the distance in a straight line; the page says that terrain is not counted. Each home objective was measured on its own map: the deployment card gives another place. Missions and maps come from a fan site, and the page says so. A short text explains "territory": your half of the table, which holds your deployment zone, split from the opponent's half by a dashed line on the map. Its source is in the library, `core-rules/5-mission-terms.md`.

## Know your enemy
`/enemies` shows a few typical armies. Each enemy unit starts closed, with the player's best answer in sight. Open, it shows one thing to watch out for, its weapons, and which squad or vehicle of the player removes the most wounds on average. "Practice with one weapon" opens the attack lesson with both units. The numbers come from a fan site that nobody has compared with a printed datasheet, and the page says so. Without enemy datasheets there is one invented practice opponent. Why it is built this way: [the decision](decisions/opponents.md).

## How to play this list
`/plan` gives each unit one main job, a reason in numbers and advice. Four questions check whether the list can stop a big vehicle, clear a crowd, hold several objectives and get far quickly. The code works this out from the datasheets, never a language model. Damage numbers are averages, with everything in range. See the [jobs and checks](backend-design.md#army-plan).

## The player's army
On `/list`, paste an export from the official app. The list stays on the player's computer. The page shows its name, source, points and detachment when available. Known units link to their guides; others say "No datasheet yet". The player can replace or stop using the pasted list.

Below the units, "Ideas for your list" shows at most five weapon swaps that the datasheets allow and the free points pay for. Each has its price and the average damage before and after, against three kinds of enemy. A price that is not in the library is never guessed. New units are not suggested yet, because their points are missing. Why it is built this way: [the decision](decisions/improve-list.md).

Lessons use the practice army unless the list has at least two known units, with a usable shooting weapon and a usable melee weapon. The page says when this happens.

The app also reads `<faction>/` in the owner's private [library](library.md). A changed file counts after a minute:

| File | What |
| :--- | :--- |
| `army-lists/*.txt` | The list, exported from the official app |
| `datasheets/*.md` | One unit each |
| `*codex-detachments.md`, `*points.md` | The detachments as printed, and the points of their enhancements |
| `army-notes.json`, key `examples` | Optional. One small case per ability of a datasheet, by its printed name: `text`, and `dice`, `sums` or `distance` when they help. A sum has `when`, `parts` and `result`. Abilities of the core rules get theirs from the code |
| `army-notes.json`, key `words` | Optional. Words of this army, such as its doctrines: `name`, `means`, `forms` (how the word is written in the texts) and, when the player picks one of several, `choices` with `name` and `means`. Common words of the game are in `Glossary.cs` |
| `army-notes.es.json` | Optional. The same notes in Spanish. Without it, Spanish shows the English ones |
| `army-notes.json` | Optional. What only this army can do: `steps` (same fields as `Step.cs`), `stratagems` (same fields as `Stratagem.cs`), and `abilities` (name of an ability on the datasheet, then our plain words) |

`core-rules/battlefield.json`, and `battlefield.es.json` in Spanish, hold the missions in our words, and for each table its map and the place of the home objective in inches from the left and the top.

A weapon that the attack lesson cannot show correctly yet stays out of the picker, with the reason.

## Match sizes
| Size | Points | Detachment points | Rounds | Table | Status |
| :--- | :-: | :-: | :-: | :--- | :--- |
| Combat Patrol | boxed | - | 5 | 44" x 30" | later |
| **Incursion** | **1000** | **2** | **5** | **44" x 60"** | **now** |
| Strike Force | 2000 | 3 | 5 | 44" x 60" | later |

Detachment points are confirmed by the 11th edition files in the library. Incursion's table and rounds come from public guides. The Combat Patrol row is unverified: check it against the rulebook before switching it on.

### Adding a size
1. Set `Playable` in `GameFormat.All` and verify its numbers.
2. Store the player's chosen size and use its points as the goal in `GetProgress`. Today the goal is always Incursion.
3. Tag cards that only apply to some sizes. Combat Patrol has no points goal, so it needs its own progress measure.

Progress is stored per card, not as points, so nothing the player has learned is lost.

## Not doing
Rules text, datasheets or official art in the app or repo. Accounts, until phase 2.
