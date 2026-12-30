---
role: tester
level: 1
at: API=881903b, UI=a08a393, extractor=3f9261c
setup: docs/canaries/fixtures.py setup edge-test
edit: extractor/tests/test_lines.py
read: extractor/extract_datasheet.py
verify: docs/canaries/fixtures.py check edge-test && cd extractor && python3 -m unittest discover tests
---
Create one new file, `extractor/tests/test_lines.py`. It tests only the function `tidy` in `extract_datasheet.py`. Start it exactly like this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_datasheet as sheet


class LineTests(unittest.TestCase):
```

`tidy` repairs an inch mark that was read as the letter i or as a degree sign after a number. Write one test for each of these:

1. The letter i after a number becomes an inch mark.
2. A degree sign after a number becomes an inch mark.
3. An i that does not follow a number stays, also at the end of a word.
4. A space is put between an inch mark and `R.`

The check plants bugs in `tidy` and runs your tests: each bug has to make a test fail. End the file with the two lines that start `unittest.main()`.
