---
name: review-slice
description: Review a finished slice or diff for correctness, query performance and the project code rules. Use before asking to commit.
---

# Review

Read `git diff` and new files. Report findings as `file:line`, worst first. Do not rewrite unless asked.

1. Does it do what was asked, including not-found and empty cases?
2. Is every input validated and bounded (lengths, page size)?
3. Queries: tracking, over-fetching, N+1, missing index, unstable paging.
4. More than 3 parameters, unused abstraction, code another slice already has.
5. `CancellationToken` passed down.
6. Tests would fail if the behaviour broke.
7. No game data or secrets in the diff.

Finish with build and test results.
