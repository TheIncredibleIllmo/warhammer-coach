---
role: tester
level: 1
edit: extractor/tests/test_ranking.py
read: extractor/tests/test_ask.py
verify: cd extractor && python3 -m unittest -v tests/test_ranking.py > ../.gemma/ranking.log 2>&1; grep -q "Ran 3 tests" ../.gemma/ranking.log && tail -1 ../.gemma/ranking.log | grep -q "^OK" || { cat ../.gemma/ranking.log; exit 1; }
---
Create one new file, `extractor/tests/test_ranking.py`. Change no other file.

Start it with exactly this:

```python
"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ask
```

Then one class `RankingTests(unittest.TestCase)` with exactly these 3 tests:

1. `test_a_rare_word_counts_more_than_a_common_one`: `chunks = [("a", "harbor crane"), ("b", "harbor boat"), ("c", "harbor boat")]`. `ask.search("harbor crane", chunks, 1)` equals `[("a", "harbor crane")]`.
2. `test_a_short_passage_goes_before_a_long_one`: `chunks = [("long", "crane rope sail mast deck hull"), ("short", "crane")]`. The first of `ask.search("crane", chunks, 2)` equals `("short", "crane")`.
3. `test_one_and_many_are_the_same_word`: `ask.words("Boats and a boat")` equals `["boat", "boat"]`.

End with:

```python
if __name__ == "__main__":
    unittest.main()
```
