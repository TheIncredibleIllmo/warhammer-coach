---
role: implementer
level: 2
tool: antigravity
edit: extractor/common.py, extractor/ask.py
read: extractor/tests/test_library.py, extractor/tests/test_chunks.py, extractor/tests/test_ask.py, extractor/AGENTS.md
verify: cd extractor && python3 -m unittest tests.test_library tests.test_chunks tests.test_ask tests.test_common tests.test_answer
---
The rules texts live in the owner's private Azure Blob container `library`, and no longer in a folder. Let `ask.py` read them from there. The tests are the contract; do not change them.

**`common.py`**
- A context manager `library()` gives a folder with the texts. `WH_DATA` set: that folder, untouched. Otherwise a temporary folder that is always deleted afterwards.
- It fills the folder with two calls side by side, for `*.md` and `*.txt`: `az storage blob download-batch --source library --destination <folder> --pattern <pattern> --account-name <account> --auth-mode login --only-show-errors`, captured as text. Find `az` with `shutil.which`.
- The account comes from `COACH_LIBRARY`, else from `~/.config/warhammer-coach/library.json` (key `account`).
- Every problem ends in `SystemExit` with one plain sentence that says what to do.
- Keep `DATA_DIR` for now: two other scripts still use it, another task removes it.

**`ask.py`**
- `load_chunks(folder, legends=False, faction=None)` reads `*.txt` and `*.md`, ordered by name, without `archive/`, `army-lists/` and `register.md`.
- The header of a text, from a first line `---` to the next one, is left out.
- A Markdown text over 6,000 characters is cut at its `## ` headings. The name of such a piece is `file, Heading`, where the heading ends at the first run of three spaces.
- `main` loads the chunks inside `library()` and answers after the folder is gone.

Standard library only, Python 3.9.
