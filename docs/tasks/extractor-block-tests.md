---
role: tester
level: 1
edit: extractor/tests/test_blocks.py
read: extractor/tests/test_lines.py
verify: cd extractor && python3 -m unittest -v tests/test_blocks.py > ../.gemma/blocks.log 2>&1; grep -q "Ran 3 tests" ../.gemma/blocks.log && tail -1 ../.gemma/blocks.log | grep -q "^OK" && [ $(grep -c "assertEqual" tests/test_blocks.py) -eq 3 ] || { cat ../.gemma/blocks.log; exit 1; }
---
Create one new file, `extractor/tests/test_blocks.py`. Start it exactly like this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_datasheet as sheet


def line(text, y):
    return {"t": text, "y": y, "x": 0, "h": 10, "w": 50}


class BlockTests(unittest.TestCase):
```

Add three tests to the class. Each has one `self.assertEqual`:

1. `test_weapon_names_joins_abilities_on_a_second_line`:
   `sheet.weapon_names([line("Test rifle", 0), line("[HEAVY]", 12), line("Test blade", 60)])` equals

```python
[{"t": "Test rifle [HEAVY]", "y": 5, "banner": []}, {"t": "Test blade", "y": 65, "banner": []}]
```

2. `test_paragraphs_joins_lines_that_are_close`:
   `sheet.paragraphs([line("Stand Firm: Hold the", 0), line("line.", 12)])` equals `["Stand Firm: Hold the line."]`

3. `test_paragraphs_starts_again_at_a_new_ability`:
   `sheet.paragraphs([line("Stand Firm: Hold.", 0), line("Run Fast: Move.", 12)])` equals `["Stand Firm: Hold.", "Run Fast: Move."]`

End the file with:

```python


if __name__ == "__main__":
    unittest.main()
```
