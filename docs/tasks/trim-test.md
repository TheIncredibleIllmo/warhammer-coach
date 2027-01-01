---
role: implementer
level: 1
edit: tools/test_trim.py
read: tools/trim.py, tools/test_format_age.py
verify: test -f tools/test_trim.py && cd tools && python3 -m unittest test_trim
---
Write one new file, `tools/test_trim.py`, with `unittest`. It tests `trim.failures_only(text, limit)`. Import it with `import trim`, as `test_format_age.py` imports its module. Do not change `trim.py`.

Four tests:
1. Color codes are removed: `failures_only("\x1b[31merror: broken\x1b[0m")` returns exactly `"error: broken"`.
2. A failing line is kept together with the line after it, and a line before it is dropped: for `"ok one\nTest failed here\nsecond line\nok two"` the result is exactly `"Test failed here\nsecond line"`.
3. Nothing to report keeps the last 15 lines: for 20 lines `"line 1"` to `"line 20"` the result starts with `"line 6"` and ends with `"line 20"`.
4. The limit cuts the result: for `"error " + "x" * 50` and `limit=10` the result has length 10.
