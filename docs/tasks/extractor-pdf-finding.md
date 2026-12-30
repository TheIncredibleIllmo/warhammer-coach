---
role: tester
level: 1
edit: extractor/tests/test_pdf_to_text.py
read: extractor/pdf_to_text.py
verify: cd extractor && python3 -m unittest -v tests/test_pdf_to_text.py > ../.gemma/pdf.log 2>&1; grep -q "Ran 3 tests" ../.gemma/pdf.log && tail -1 ../.gemma/pdf.log | grep -q "^OK" && grep -q "test_reads_the_pdf_into_the_chosen_folder" tests/test_pdf_to_text.py && grep -q "assert_called_once_with" tests/test_pdf_to_text.py || { cat ../.gemma/pdf.log; exit 1; }
---
Change one test in `extractor/tests/test_pdf_to_text.py`. Leave everything else as it is.

1. Rename `test_saves_the_text_in_the_chosen_folder` to `test_reads_the_pdf_into_the_chosen_folder`.
2. In that test, replace the line that starts with `self.assertEqual(run.call_args.args[0][-1]` by exactly this:

```python
        run.assert_called_once_with(
            ["osascript", "-l", "JavaScript", "-e", pdf_to_text.EXTRACT,
             str(pdf_path), str(self.top / "data/core-rules/My Rules.txt")], check=True)
```
