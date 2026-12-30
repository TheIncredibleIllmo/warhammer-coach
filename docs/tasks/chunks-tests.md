---
role: tester
level: 1
edit: extractor/tests/test_chunks.py
read: extractor/ask.py, extractor/tests/test_ask.py
verify: cd extractor && python3 -m unittest discover tests && [ $(grep -c "    def test_" tests/test_chunks.py) -eq 3 ]
---
Create one new file, `extractor/tests/test_chunks.py`. It tests `load_chunks` in `ask.py`. Copy the top of `test_ask.py` (the docstring, the imports, the `sys.path` line and `import ask`) and its last two lines.

Write one class, `ChunkTests`, with one helper and three tests.

The helper `load(self, files, **options)`: makes a temporary folder, writes each file of the dictionary `files` (name to text) into it, sets `ask.DATA_DIR` to that folder with `mock.patch.object`, and returns `ask.load_chunks(**options)`.

1. `test_each_long_page_is_its_own_chunk`: one file `x.txt` with the text `"start\n[PDF page 1]\n" + "a" * 100 + "\n[PDF page 2]\n" + "b" * 100`. The result is `[("x.txt, page 1", "a" * 100), ("x.txt, page 2", "b" * 100)]`.
2. `test_nearly_empty_pages_are_left_out`: the same, but page 2 has the text `"b"`. Only page 1 is in the result.
3. `test_legends_only_come_when_asked_for`: one file with the name `ask.LEGENDS` and the text `"old"`. `load(...)` gives `[]`, and `load(..., legends=True)` gives `[(ask.LEGENDS, "old")]`.
