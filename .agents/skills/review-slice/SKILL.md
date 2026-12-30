---
name: review-slice
description: Review a finished change, API or UI, for correctness, performance and the project rules. Use before committing.
---

# Review

Read `git diff` and new files. Report findings as `file:line`, worst first. Do not rewrite unless asked.

## Always
1. Does it do what was asked, including empty, not-found and failure cases?
2. Would the tests fail if the behaviour broke?
3. More than 3 parameters, an abstraction with one use, or code that already exists elsewhere?
4. Any game text, Games Workshop art or secret in the diff?
5. Rules taught to the player: checked against the local rulebook, with the right section number?

## API
6. Input validated and bounded. `CancellationToken` passed down.
7. Queries: over-fetching, N+1, tracking, missing index, unstable paging.

## UI
8. State in the right place (table in `ui-feature`), nothing stored twice.
9. Loading, error and empty states. Works by keyboard and at 390 px.
10. Meaning never carried by colour alone.

Finish with the results of the checks you ran.
