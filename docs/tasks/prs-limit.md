---
role: implementer
level: 2
edit: tools/prs.py, tools/test_prs.py
read: tools/repos.py
verify: python3 -m unittest tools/test_prs.py && grep -qi "limit" tools/prs.py && [ $(grep -c "def test_" tools/test_prs.py) -ge 11 ]
---
When the hourly limit of GitHub is used up, `tools/prs.py` says "check authentication and network". That is wrong and costs time.

1. When gh answers with a rate limit (its error text has "rate limit", in any case, or the answer has an error with type `RATE_LIMIT`), the reason is: "the hourly GitHub limit is used up; wait, do not try again and again". This holds for a call that fails and for an answer that comes back with `errors`.
2. Do not ask GitHub for the name of a repo: read it from `git remote get-url origin` in that folder. It can be `https://github.com/<owner>/<name>.git` or `git@github.com:<owner>/<name>.git`, with or without `.git`. Any other address is reported as "origin is not a GitHub repo".
3. Every other message stays. Print nothing else of what gh said: it can hold private data.

Write the tests first, in the style of the file, with the stand-in for gh. The tests work without network. Tests that exist keep their meaning; only their setup may change, because the name now comes from git.
