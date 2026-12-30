# How Gemma did

`gemma4:12b`, local, through Cline. All tasks up to 2026-12-30.

**Short answer:** good at one small file with an exact recipe, and free. It needs a careful task text and a real review, because it can pass the check with weak work.

| Task | Checks | Sessions | Tokens in + out | Time | After review |
| :--- | :--- | :-: | :-: | :-: | :--- |
| `player-schema-test` | passed | 2, handover forced for a test | not logged | 82 s | **Thrown away.** The test could never fail |
| `format-list-story` | passed | 1 | not logged | 80 s | Used |
| `die-face-story` | passed | 1 | 26,628 | 65 s | Used. Ignored the test style it was asked for |
| `extractor-ask-test` | passed | 1 | 47,025 | 189 s | Used after tidying |
| `extractor-datasheet-test` | passed | 1 | 75,426 | 118 s | Used after tidying |
| `language-picker-story` | passed | 2, checks failed once | 69,696 | 247 s | Used after tidying |
| `spanish-page-stories` | passed | 1 | 73,417 | 99 s | Used, one blank line added |
| `roles-in-token-doc` | passed | 1, used its whole time budget | 95,856 | 350 s | Used, one blank line added. Slow because the Mac was busy, see below |

- **8 of 8** passed their checks, **7 of 8** were worth keeping. None had to move up to a bigger model.
- The six logged tasks took 64,675 tokens and 178 s on average. They cost no money and no quota.
- The two extractor tests caught **8 of 9** bugs that Claude put into the code on purpose. The ninth slipped through because of a weak example in Claude's task text.

## Is this fair to Gemma?
Checked on 2026-12-30, from the time of every step in its logs. Four things made it look worse than it is:

| What | Measured | Changed |
| :--- | :--- | :--- |
| It shares the Mac with the pipelines | `roles-in-token-doc` took 350 s while two pipelines ran. The same task again: 121 s, same result. Speed fell from about 60 to 16 tokens per second. Likely cause, not proven | Time limit 10 minutes instead of 5. The report shows `Out per second` |
| Its tokens were counted differently | Cline reports no cache, so everything it reads again counts in full. The other tools list that apart | Compare tools by `With cached` |
| Some tasks had the wrong shape | A new file takes 3 to 5 steps. Three small edits in one existing file take 6 to 9, and each step sends everything again: 96,000 to 122,000 tokens for three lines | Gemma gets new files, or one edit in one place |
| A stopped session was not really stopped | Cline's inner program lived on and could block the runner | The runner now stops all of it |

Between 71% and 99% of what it writes is thinking. With `--thinking none` one task was no cheaper (one run), and the other broke its edit and failed the check. So thinking stays on.

## Compared
| | Runs | Passed | Tokens per passed task, with cached | Work |
| :--- | :-: | :-: | :-: | :--- |
| Gemma | 6 | 6 of 6 | 64,675 | One small file |
| Antigravity | 9 | every judged run | 161,664 | Heavier: a feature, a layout test, tool fixes in one to three files |
| Claude Sonnet | 1 | 1 of 1 | 378,343 | One slice |

The work differs, so this is no ranking. Eight tasks are also too few for a firm verdict: the router waits for ten runs.

## Good and bad
| Good | Bad |
| :--- | :--- |
| Follows an example file closely | Does what the check wants, not always what the text asks |
| Finished every task within its three sessions | Small untidiness: unused variables, an import inside a function, a needless `await` |
| Repairs its own work from the error message | Cannot tell whether its test is any good |

## So we do this
1. Give it tests, stories and texts: one new file, or one edit in one place, with exact names and values. No design, no rules of the game, no second file. A change of a few lines in several places is quicker done by hand.
2. For a test, break the code on purpose before accepting it.
3. Weak work that passed gets `tools/usage.py reject <name>`, so the numbers stay honest.

Numbers come from `tools/usage.py report`. The two unlogged tasks ran before the ledger existed.
