---
role: tester
level: 1
edit: extractor/tests/test_bullets.py
read: extractor/tests/test_blocks.py
verify: cd extractor && python3 -m unittest -v tests/test_bullets.py > ../.gemma/bullets.log 2>&1; grep -q "Ran 3 tests" ../.gemma/bullets.log && tail -1 ../.gemma/bullets.log | grep -q "^OK" || { cat ../.gemma/bullets.log; exit 1; }
---
Create one new file, `extractor/tests/test_bullets.py`. Change no other file.

Start it with exactly this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_datasheet as sheet


def line(text, y, x=0.1):
    return {"t": text, "x": x, "y": y, "h": 10}
```

Then one class `BulletTests(unittest.TestCase)` with exactly these 3 tests:

1. `test_every_bullet_starts_a_paragraph`: `sheet.paragraphs([line("• one", 0), line("▪ two", 12)])` equals `["• one", "• two"]`.
2. `test_a_bullet_further_right_is_a_sub_bullet`: `sheet.paragraphs([line("• one", 0), line("• inner", 12, 0.2)])` equals `["• one", "  - inner"]`.
3. `test_a_banner_belongs_to_the_weapon_below_it`: `names = sheet.weapon_names([line("HUNTER: big", 0), line("Test rifle", 12), line("Test blade", 24)])`. Then `[n["t"] for n in names]` equals `["Test rifle", "Test blade"]`, and `[n["banner"] for n in names]` equals `[["HUNTER: big"], []]`.

End with:

```python
if __name__ == "__main__":
    unittest.main()
```
