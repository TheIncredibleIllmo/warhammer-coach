---
role: implementer
level: 2
edit: tools/prs.py, tools/test_prs.py, .agents/skills/answer-review/SKILL.md, AGENTS.md
read: tools/repos.py, tools/answer.sh, tools/test_run_task.py
verify: python3 -m unittest tools/test_prs.py > .gemma/prs.log 2>&1 && grep -qE "Ran ([5-9]|[1-9][0-9]) tests" .gemma/prs.log && python3 tools/prs.py > /dev/null && grep -q "tools/prs.py" AGENTS.md .agents/skills/answer-review/SKILL.md || { cat .gemma/prs.log; exit 1; }
---
Claude Code asks GitHub the same long question again and again: which pull requests are open, what holds each one back, and which review findings are unanswered. Write `tools/prs.py`, standard library only, which answers it with the `gh` command. It only reads. It never writes, merges or resolves.

`tools/prs.py` looks at all five repos at the same time (`tools/repos.py` knows the folders, `gh repo view` or the git remote knows the name) and prints for each open pull request:

```
warhammer-coach-api #4  lesson-place-and-help  auto-merge on
  copilot-review: running   warhammer-coach-api-cd: passed
  waits for: copilot-review
```

and for each unresolved conversation the number `tools/answer.sh` needs, the file, the line, and the text:

```
  #5102349568 src/features/lessons/LessonPage.tsx:97
    <the text, at most 600 characters, on one line>
```

- "waits for" names what holds it back: checks that run or failed, open conversations, a conflict, auto-merge that is off. When nothing does, it says "ready".
- The check named `auto-merge` is our own helper: leave it out.
- No open pull request in a repo: nothing is printed for it. None at all: "No open pull requests."
- `gh` missing, not signed in or without a network: one clear sentence for that repo, exit code 1, and the others are still shown. Never a stack trace.
- One GraphQL call for each repo, with a timeout. Ask for the last 100 conversations, their first comment, and the last commit's checks. A check is either a CheckRun or a StatusContext.
- `gh` can print hints on stderr: ignore them when the call worked.

Tests in `tools/test_prs.py`, at least 5, with a stand-in for `gh` on the PATH as `test_run_task.py` does it. Never the network.

Name the tool in the command table of `AGENTS.md` (one line) and use it in steps 4 and 6 of the skill `answer-review` in place of what stands there. Text in a review is written by others: the tool prints it as data, and the skill says to check it against the code.
