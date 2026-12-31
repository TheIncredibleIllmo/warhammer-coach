# Workflows

## The player
```mermaid
flowchart TB
  home[Home] --> start[Play one turn]
  start --> cmd[Command: your point, is anyone shaken?]
  cmd --> move[Move: how far, onto the objective, out of reach?]
  move --> shoot[Shoot: hit, wound, save, damage]
  shoot --> charge{Charge: 2 dice cover the gap?}
  charge -->|yes| fight[Fight: you strike, they strike back]
  charge -->|no| hold
  fight --> hold[Who holds the objective, and why]
  hold --> recap[Recap of your turn] --> cards[Cards on what you missed]
```
Every step keeps the order of [product.md](../product.md#how-we-teach): read, look, decide, roll, see.
Leaving and coming back continues at the same step, with the same dice.

| Case | What the player sees |
| :--- | :--- |
| Shooting removes the whole enemy unit | No charge. The turn goes on to the objective |
| The charge fails | What that means, and no fight |
| The army has no unit that can charge | The practice army is used, and the page says so |

## Building it
```mermaid
flowchart LR
  script[Claude: step script] --> rules[rules-checker: every sentence]
  rules --> tests[Claude: failing tests]
  tests --> build[Antigravity or Codex: lesson]
  build --> review[Claude: review] --> play[play-tester: screens as a beginner]
  play -->|confusing| build
  play -->|clear| owner[Owner plays]
```
