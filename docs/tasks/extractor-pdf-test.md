---
role: tester
level: 1
edit: extractor/tests/test_pdf_to_text.py
read: extractor/pdf_to_text.py
verify: cd extractor && python3 -m unittest -v tests/test_pdf_to_text.py > ../.gemma/pdf.log 2>&1; grep -q "Ran 3 tests" ../.gemma/pdf.log && tail -1 ../.gemma/pdf.log | grep -q "^OK" || { cat ../.gemma/pdf.log; exit 1; }
---
Create `extractor/tests/test_pdf_to_text.py` with Python's `unittest`. It tests `main` of `pdf_to_text.py`. It never starts `osascript`: every test replaces `pdf_to_text.subprocess.run`.

Start the file with exactly this:

```python
"""python3 -m unittest discover tests"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pdf_to_text


class PdfToTextTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()

    def run_main(self, *arguments):
        """Run main with these arguments. Returns the stand-in for subprocess.run and what was printed."""
        output = io.StringIO()
        with mock.patch.object(sys, "argv", ["pdf_to_text.py", *arguments]), \
                mock.patch.object(pdf_to_text, "DATA_DIR", self.top / "data"), \
                mock.patch("pdf_to_text.subprocess.run") as run, \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            pdf_to_text.main()
        return run, output.getvalue()
```

Then exactly these 3 tests in the same class:

1. `test_saves_the_text_in_the_chosen_folder`: write a file `self.top / "My Rules.pdf"` with `write_bytes(b"x")`. Call `run, printed = self.run_main(str(self.top / "My Rules.pdf"), "core-rules")`. `run.call_args.args[0][-1]` equals `str(self.top / "data/core-rules/My Rules.txt")`. The folder `self.top / "data/core-rules"` exists. `"My Rules.txt"` is in `printed`.
2. `test_a_missing_file_is_named`: `self.run_main(str(self.top / "nothing.pdf"), "core-rules")` raises `SystemExit`, and `"nothing.pdf"` is in the text of the exception. The folder `self.top / "data"` does not exist afterwards.
3. `test_an_unknown_folder_is_refused`: with an existing pdf file, `self.run_main(str(pdf), "orks")` raises `SystemExit`.

End with `if __name__ == "__main__": unittest.main()`.
