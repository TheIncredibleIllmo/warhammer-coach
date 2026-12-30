---
role: tester
level: 1
edit: extractor/tests/test_common.py
read: extractor/common.py
verify: cd extractor && python3 -m unittest -v tests/test_common.py > ../.gemma/common.log 2>&1; grep -q "Ran 3 tests" ../.gemma/common.log && tail -1 ../.gemma/common.log | grep -q "^OK" || { cat ../.gemma/common.log; exit 1; }
---
Create `extractor/tests/test_common.py` with Python's `unittest`. It tests the function `ollama` of `common.py`. Never call the network: every test replaces `common.urllib.request.urlopen`.

Start the file with exactly this:

```python
"""python3 -m unittest discover tests"""
import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common

URLOPEN = "common.urllib.request.urlopen"
```

One class `OllamaTests(unittest.TestCase)` with exactly these 3 tests:

1. `test_sends_the_body_without_streaming_and_returns_the_answer`: inside `with mock.patch(URLOPEN, return_value=io.BytesIO(b'{"response": "4+"}')) as urlopen:` call `common.ollama({"model": "m"})`. The result equals `{"response": "4+"}`. Then `json.loads(urlopen.call_args.args[0].data)` equals `{"model": "m", "stream": False}`.
2. `test_says_what_ollama_answered_when_it_refuses`: `error = urllib.error.HTTPError(common.URL, 404, "Not Found", {}, io.BytesIO(b"no such model"))`. With `mock.patch(URLOPEN, side_effect=error)`, `common.ollama({})` raises `SystemExit`, and the text of the exception equals `"Ollama error: no such model"`.
3. `test_says_so_when_ollama_is_closed`: with `side_effect=urllib.error.URLError("refused")`, `common.ollama({})` raises `SystemExit`, and `"Open the Ollama app"` is in its text.

End with `if __name__ == "__main__": unittest.main()`.
