---
role: implementer
level: 1
edit: tools/rules_header.py
read: tools/test_rules_header.py
verify: cd tools && python3 -m unittest test_rules_header
---
Create one new file, `tools/rules_header.py`, with one function. The tests in `tools/test_rules_header.py` say what it must do.

- First line: a docstring, `"""The header on top of every text of the library: key and value, one per line."""`
- `def read_header(text):` returns two things: a dictionary and the rest of the text.
- Split with `lines = text.splitlines(keepends=True)`.
- When there are no lines, or the first line without spaces is not `---`, return `{}, text`.
- Go through the other lines with `for number, line in enumerate(lines[1:], start=1):`
  - When the line without spaces is `---`, return the dictionary and `"".join(lines[number + 1:])`.
  - Else, when there is a `:` in the line, split it with `line.partition(":")`. The key is stripped and in lower case, the value is stripped.
- After the loop there was no end: return `{}, text`.

Nothing else. Four spaces for each level. No imports.
