---
role: tester
level: 1
edit: extractor/tests/test_lines.py
read: extractor/tests/test_datasheet.py
verify: cd extractor && python3 -m unittest -v tests/test_lines.py > ../.gemma/lines.log 2>&1; grep -q "Ran 3 tests" ../.gemma/lines.log && tail -1 ../.gemma/lines.log | grep -q "^OK" && [ $(grep -c "subTest" tests/test_lines.py) -eq 1 ] || { cat ../.gemma/lines.log; exit 1; }
---
Create one new file, `extractor/tests/test_lines.py`. Start it exactly like this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_datasheet as sheet

LOW = {"t": "KEYWORDS", "y": 50, "h": 10}
HIGH = {"t": "Keywords again", "y": 20, "h": 4}


class LineTests(unittest.TestCase):
```

Add three tests to the class:

1. `test_tidy_repairs_the_inch_mark`: loop over these cases with `with self.subTest(text=text):`, and check `sheet.tidy(text)` with `self.assertEqual`.

```python
        cases = [
            ("Range 24i", 'Range 24"'),
            ("Move 6° away", 'Move 6" away'),
            ("within 12iR.", 'within 12" R.'),
            ("1in", "1in"),
            ("hit it", "hit it"),
        ]
```

2. `test_find_takes_the_highest_line`: `sheet.find([LOW, HIGH], "keywords")` is `HIGH`, and `sheet.find([LOW, HIGH], "wargear")` is `None`.
3. `test_centre_is_the_middle_of_the_line`: `sheet.centre(LOW)` is `55`.

End the file with:

```python


if __name__ == "__main__":
    unittest.main()
```
