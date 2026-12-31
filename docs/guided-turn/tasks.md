# Tasks

One group of requirements each, under 300 words. The task files are written when their turn comes, against
the code as it is then.

## Slice 1: the turn as a lesson
| # | Task | Who | Needs | Done when |
| :-: | :--- | :--- | :-: | :--- |
| 1 | Step script: every step, question, answer rule, help, in both languages | Claude | - | rules-checker finds nothing wrong |
| 2 | Failing API tests for `play-turn` | Claude | 1 | They fail for the right reason |
| 3 | Lesson up to shooting | Antigravity or Codex | 2 | Tests of those steps pass |
| 4 | Charge, fight, objective, recap | Antigravity or Codex | 3 | All tests pass |
| 5 | Page test and story with practice units | Antigravity or Codex | 4 | `npm test` passes five times |
| 6 | End to end in both languages, and on a phone | Antigravity or Codex | 4 | `tools/stack.sh e2e` passes |
| 7 | Screens as a first-time player | play-tester | 5 | No open confusion |
| 8 | Play it | Owner | 7 | Owner's words on what is unclear |

## Slice 2: the table strip
Contract (Claude), then in parallel: the API fills the positions (Codex), the drawing and its stories
(Antigravity, in its own copy), texts for screen readers (in the same task as the drawing).

## Can run beside it, needing no contract
Advice for the list (who protects whom), leaders in the attack lesson, missing stories and tests.
