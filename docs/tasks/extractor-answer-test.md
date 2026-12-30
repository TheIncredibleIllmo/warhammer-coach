---
role: tester
level: 1
edit: extractor/tests/test_answer.py
read: extractor/ask.py
verify: cd extractor && python3 -m unittest -v tests/test_answer.py > ../.gemma/answer.log 2>&1; grep -q "Ran 3 tests" ../.gemma/answer.log && tail -1 ../.gemma/answer.log | grep -q "^OK" || { cat ../.gemma/answer.log; exit 1; }
---
Create `extractor/tests/test_answer.py` with Python's `unittest`. It tests `answer` of `ask.py`. It never calls a model: every test replaces `ask.ollama`.

Start the file with exactly this:

```python
"""python3 -m unittest discover tests"""
import argparse
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ask

CHUNKS = [("core-rules/a.txt", "charge roll"), ("core-rules/b.txt", "charge move"), ("core-rules/c.txt", "shoot")]


class AnswerTests(unittest.TestCase):
    def run_answer(self, question, top=6):
        """Ask with a stand-in for the model. Returns the stand-in and what was printed."""
        output = io.StringIO()
        args = argparse.Namespace(top=top, model="test-model")
        with mock.patch.object(ask, "ollama", return_value={"response": "  Two dice.  "}) as model, \
                contextlib.redirect_stdout(output):
            ask.answer(question, CHUNKS, args)
        return model, output.getvalue()
```

Then exactly these 3 tests in the same class:

1. `test_a_question_without_a_match_never_asks_the_model`: `model, printed = self.run_answer("banana")`. `model.assert_not_called()`. `"Nothing in your files matches"` is in `printed`.
2. `test_only_the_matching_passages_are_sent`: `model, printed = self.run_answer("charge")`. `request = model.call_args.args[0]`. `request["model"]` equals `"test-model"`. `"core-rules/a.txt"` and `"core-rules/b.txt"` are in `request["prompt"]`. `"core-rules/c.txt"` is not in `request["prompt"]`.
3. `test_the_answer_names_its_sources`: `model, printed = self.run_answer("charge roll", top=1)`. `"Two dice."` is in `printed`. `"Searched: core-rules/a.txt"` is in `printed`. `"core-rules/b.txt"` is not in `printed`.

End with `if __name__ == "__main__": unittest.main()`.
