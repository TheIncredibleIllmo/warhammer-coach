---
edit: extractor/tests/test_ask.py
read: extractor/ask.py
verify: cd extractor && python3 -m unittest -v tests/test_ask.py 2>&1 | tee /dev/stderr | grep -q "Ran 4 tests" && python3 -m unittest tests/test_ask.py
---
Create `extractor/tests/test_ask.py` with Python's `unittest`. It tests functions of `ask.py`. Never call Ollama or the network.

Start the file with exactly this:

```python
"""python3 -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ask
```

One class `AskTests(unittest.TestCase)` with exactly these 4 tests:

1. `test_words_drops_small_words_and_plurals`: `ask.words("What are the Phases of a turn?")` equals `["phase", "turn"]`.
2. `test_words_keeps_the_plus_of_a_roll`: `ask.words("a 4+ save")` equals `["4+", "save"]`.
3. `test_search_puts_the_best_match_first`: chunks are `[("a", "move the unit"), ("b", "charge roll charge roll"), ("c", "shoot")]`. `ask.search("charge roll", chunks, 2)` equals `[("b", "charge roll charge roll")]`, because chunks that match nothing are left out.
4. `test_load_chunks_skips_other_factions`: make a temporary folder with `core-rules/x.txt`, `custodes/y.txt` and `space-marines/z.txt`, each with the text `"hello"`. Use `mock.patch.object(ask, "DATA_DIR", folder)` with `folder` as a `Path`. `ask.load_chunks(faction="custodes")` equals `[("core-rules/x.txt", "hello"), ("custodes/y.txt", "hello")]`.

End with `if __name__ == "__main__": unittest.main()`.
