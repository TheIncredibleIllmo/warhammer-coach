---
name: review-slice
description: Review a finished change, API or UI, for correctness, performance and the project rules. Use before committing.
---

# Review

Read `git diff` in the repo that changed (`git -C API diff`) and new files. Report findings as `file:line`, worst first. Do not rewrite unless asked.

## Always
1. Does it do what was asked, including empty, not-found and failure cases?
2. Would the tests fail if the behaviour broke?
3. More than 3 parameters, an abstraction with one use, or code that already exists elsewhere?
4. Any game text, Games Workshop art or secret in the diff?
5. Rules taught to the player: checked against the local rulebook, with the right section number?

## API
6. `Result` all the way, no exceptions for expected problems. Both languages.
7. Input validated and bounded. `CancellationToken` passed down.
8. Queries: over-fetching, N+1, tracking, missing index, unstable paging.

## UI
9. State in the right place (table in `ui-feature`), nothing stored twice.
10. Loading, error and empty states. Works by keyboard and at 390 px.
11. Meaning never carried by color alone. No text in a component.

## Copilot's findings on a pull request
Read them with `gh api repos/<owner>/<repo>/pulls/<n>/comments`. Check each one yourself, because some are wrong. Fix high and medium ones with a test that fails without the fix. Reply, then resolve.

Finish with the results of the checks you ran.
