---
role: tester
level: 1
tool: qwen
edit: extractor/tests/test_related_embed.py
read: extractor/related.py
verify: cd extractor && test -f tests/test_related_embed.py && python3 -m unittest tests.test_related_embed && python3 -m unittest discover tests
---
Write one new file, `tests/test_related_embed.py`, with `unittest`. It tests `related.embed`. No test may reach Ollama: patch `related.ollama`.

Start it with these lines:

```
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import related


def reply(body, url):
    return {"embeddings": [[float(text)] for text in body["input"]]}
```

Then one class `EmbedTest(unittest.TestCase)` with three tests, each inside `with patch("related.ollama", side_effect=reply) as call:`.

1. 33 texts `[str(i) for i in range(33)]`: the result is `[[float(i)] for i in range(33)]` and `call.call_count` is 2.
2. An empty list: the result is `[]` and `call.call_count` is 0.
3. Also inside `patch.dict(os.environ, {"WH_EMBED_MODEL": "lamp-model"})`: after `related.embed(["1"])`, `call.call_args.args[0]["model"]` is `"lamp-model"` and `call.call_args.args[1]` is `related.EMBED_URL`.

Change no other file.
