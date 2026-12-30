---
edit: extractor/tests/test_datasheet.py
read: extractor/extract_datasheet.py
verify: cd extractor && python3 -m unittest -v tests/test_datasheet.py 2>&1 | tee /dev/stderr | grep -q "Ran 6 tests" && python3 -m unittest tests/test_datasheet.py
---
Create `extractor/tests/test_datasheet.py` with Python's `unittest`. It tests the pure functions of `extract_datasheet.py`. Never call Ollama, subprocess or the network.

Start the file with exactly this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_datasheet as sheet
```

One class `DatasheetTests(unittest.TestCase)` with exactly these 6 tests. Use `self.subTest` for lists of pairs.

1. `test_fix_tag_repairs_small_mistakes`: `fix_tag("rapid fre 2")` is `"RAPID FIRE 2"`, `fix_tag("TORENT")` is `"TORRENT"`, `fix_tag("anti-tank 4+")` is `"ANTI-TANK 4+"`.
2. `test_fix_label_rewrites_the_brackets`: `fix_label("Test gun (heavy, blast]")` is `"Test gun [HEAVY, BLAST]"`, and `fix_label("Test gun")` is `"Test gun"`.
3. `test_clean_repairs_numbers`: `clean("06")` is `"D6"`, `clean("DG")` is `"D6"`, `clean("3^")` is `"3+"`, `clean("12i")` is `'12"'`.
4. `test_suspicious_marks_what_cannot_be_right`: `suspicious(key, value)` is `False` for `("skill", "3+")`, `("ap", "-1")`, `("d", "D6+1")`, and `True` for `("skill", "7+")`, `("ap", "1")`, `("T", "x")`.
5. `test_faction_of_finds_the_folder`: `faction_of({"FACTION KEYWORDS": ["ADEPTUS CUSTODES"]})` is `"custodes"`, `faction_of({})` is `None`, `faction_of({"FACTION KEYWORDS": ["TEST PEOPLE"]})` is `"test-people"`.
6. `test_render_leaves_out_empty_sections`: `render("X", {"STATS": ["M 5"], "LEADER": []})` equals `"DATASHEET: X\n\n## STATS\nM 5\n"`.

End with `if __name__ == "__main__": unittest.main()`.
