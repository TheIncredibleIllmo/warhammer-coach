---
role: implementer
level: 1
edit: tools/answer.sh
read: tools/answer.sh
verify: sh -n tools/answer.sh && mkdir -p .gemma/fake && printf '#!/bin/sh\necho "$*" >> "$LOG"\necho T1\n' > .gemma/fake/gh && : > .gemma/fake/log && chmod +x .gemma/fake/gh && LOG=.gemma/fake/log PATH="$PWD/.gemma/fake:$PATH" tools/answer.sh api 4 77 hello > /dev/null && LOG=.gemma/fake/log PATH="$PWD/.gemma/fake:$PATH" tools/answer.sh warhammer-coach-ui 5 78 hello > /dev/null && grep -q "warhammer-coach-api/pulls/4/comments/77/replies" .gemma/fake/log && grep -q "TheIncredibleIllmo/warhammer-coach-ui/pulls/5/comments/78/replies" .gemma/fake/log
---
`tools/answer.sh` needs the full name of a repo. With a short name such as `api` it fails with "Not Found". It should take both.

Make exactly this one edit in `tools/answer.sh`. Right after the line that starts with `owner=TheIncredibleIllmo`, add these two lines:

```
# A short name works too: api, ui, e2e or extractor.
case "$repo" in warhammer-coach*) ;; *) repo=warhammer-coach-$repo ;; esac
```

Change nothing else in the file.
