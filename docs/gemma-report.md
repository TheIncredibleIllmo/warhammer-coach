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
| `roles-in-token-doc` | passed | 1, used its whole time budget | 95,856 | 350 s | Used as it was, but slow for three lines |

- **8 of 8** passed their checks, **7 of 8** were worth keeping. None had to move up to a bigger model.
- The six logged tasks took 64,675 tokens and 178 s on average. They cost no money and no quota.
- The two extractor tests caught **8 of 9** bugs that Claude put into the code on purpose. The ninth slipped through because of a weak example in Claude's task text.

## Compared
| | Runs | Tokens per passed task | Work |
| :--- | :-: | :-: | :--- |
| Gemma | 6 | 64,675 | One small file |
| Claude Sonnet | 1 | 51,535, plus 326,808 cached | One slice |
| Antigravity | 7, two not judged because the check was wrong | 85,781, plus 1,013,827 cached in all | A feature, a layout test, fixes in two or three files |

The work differs, so this is no ranking. Eight tasks are also too few for a firm verdict: the router waits for ten runs.

## Good and bad
| Good | Bad |
| :--- | :--- |
| Follows an example file closely | Does what the check wants, not always what the text asks |
| Finished every task within its three sessions | Small untidiness: unused variables, an import inside a function, a needless `await` |
| Repairs its own work from the error message | Cannot tell whether its test is any good |

## So we do this
1. Give it tests, stories and texts: one file, exact names and values. No design, no rules of the game, no second file.
2. For a test, break the code on purpose before accepting it.
3. Weak work that passed gets `tools/usage.py reject <name>`, so the numbers stay honest.

Numbers come from `tools/usage.py report`. The two unlogged tasks ran before the ledger existed.
