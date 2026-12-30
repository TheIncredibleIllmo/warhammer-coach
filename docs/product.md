# Product rules

**Goal:** one new player learns to play a full 1000-point match and enjoys learning it.

## The loop
```mermaid
flowchart LR
  home[See my army] --> drill[Drill of 5 to 30 cards]
  drill --> answer[Pick an answer]
  answer --> why[See why, with the rulebook section]
  why --> drill
  why --> debrief[Debrief: score and missed cards]
  debrief --> home
```

## Rules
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
5. **Every answer explains itself** in our own words and names the rulebook section.
6. **Code decides the answer.** A language model may explain or suggest, never judge.

## Skills, in learning order
Turn flow, hit rolls, wound rolls, save rolls, objectives. 72 cards today.

## Match sizes
| Size | Points | Detachment points | Rounds | Table | Status |
| :--- | :-: | :-: | :-: | :--- | :--- |
| Combat Patrol | boxed | - | 5 | 44" x 30" | later |
| **Incursion** | **1000** | **2** | **5** | **44" x 60"** | **now** |
| Strike Force | 2000 | 3 | 5 | 44" x 60" | later |

Detachment points are confirmed by the local 11th edition files. Incursion's table and rounds come from public guides. The Combat Patrol row is unverified: check it against the rulebook before switching it on.

### Adding a size
1. Set `Playable` in `GameFormat.All` and verify its numbers.
2. Store the player's chosen size and use its points as the goal in `GetProgress`. Today the goal is always Incursion.
3. Tag cards that only apply to some sizes. Combat Patrol has no points goal, so it needs its own progress measure.

Progress is stored per card, not as points, so nothing the player has learned is lost.

## Not doing
Rules text, datasheets or official art in the app or repo. Accounts, until phase 2.
