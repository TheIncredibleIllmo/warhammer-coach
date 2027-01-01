# How we write for the player

The game is hard enough to overwhelm people. **The app turns the hard parts into easy ones:** it guides the player, step by step, and keeps it fun. This holds for every text on a screen, in both languages. `tools/wording.py <file>` finds what a machine can find; you read the rest aloud.

## Write an ability in this order
1. **What is it good for?** One short sentence, in everyday words.
2. **When does it work?** The phase or the moment.
3. **What do I do?** Which dice to roll, and how many.
4. **What happens?** First the good result, then the bad one.

Leave out a part that does not exist. An example then plays one case with real numbers.

## Rules
- **One idea in one sentence,** at most 20 words. Two short sentences beat one with "which", "unless" or "so that".
- **Say who does what:** "You roll 1 dice", "The enemy rolls". Never leave "it", "one" or "this" without a clear owner.
- **Say what happens,** not what would have happened: "about to lose", not "would lose".
- **Always "dice",** also for one: "Roll 1 dice". Never "die".
- **Say what to add:** "Add 1 to the hit roll", not "1 better to hit". Then show it: "A 2 now counts as a 3."
- **A number comes with its meaning:** "On a 4, 5 or 6" or "On a 4 or more".
- **Explain a game word the first time** it stands on a screen, in a few words: "battle-shocked: it lost its nerve and cannot hold objectives". If a plain word does the job, use that.
- **Tell the player why to care:** "Use it on a big squad."
- **Friendly, never childish.** Talk to the player as "you". No jokes about a mistake, no drama.
- **Never bend a rule to make it shorter.** Keep every condition, number and limit. If it does not fit, write one more sentence.

## Before and after
| Hard | Easy |
| :--- | :--- |
| Each time it would lose a wound, roll one die. On a 4+ the wound is not lost. | This unit can shrug off damage. Roll 1 dice for each wound it is about to lose. On a 4 or more, it keeps that wound. |
| Cada vez que perdería una herida, tira un dado. Con 4+ no la pierde. | Esta unidad puede aguantar el daño. Tira 1 dado por cada herida que está por perder. Con 4 o más, no pierde esa herida. |
| Best on the charge: 1 better to wound in the turn its unit charged. | This weapon is best when you charge. In that turn, add 1 to its wound rolls. |
| Mejor al cargar: hiere con 1 menos en el turno en que su unidad cargó. | Esta arma es mejor cuando cargas. En ese turno, suma 1 a sus tiradas para herir. |
| A critical hit, normally a 6, counts as 1 more on top. | Lucky rolls hit twice. Each critical hit (normally a 6) gives you 1 extra hit. |

## Spanish
Mexican Spanish with "tú", and the words of [`spanish.md`](spanish.md). Write it as a Mexican player would say it at the table; do not translate word for word. "Tira 1 dado", "Sacas un 4", "Suma 1", "de inmediato". Both languages say the same, with the same numbers.

## Check yourself
Read it once, aloud, as somebody who never played. Can you say what to do with the dice now? If you had to read it twice, write it again.
