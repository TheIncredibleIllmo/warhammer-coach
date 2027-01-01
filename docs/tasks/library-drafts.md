---
role: implementer
level: 2
edit: extractor/common.py, extractor/pdf_to_text.py, extractor/extract_datasheet.py, extractor/README.md
read: extractor/tests/test_pdf_to_text.py, extractor/tests/test_datasheet.py, extractor/AGENTS.md
verify: cd extractor && python3 -m unittest discover tests && ! grep -rn "DATA_DIR\|40k-core-rules-text" --include=*.py --include=README.md .
---
The finished rules texts live in the owner's private Azure Blob container and no longer on this computer. The two scripts that make texts now write a draft, and the owner uploads it after a look.

- `common.py`: `DRAFTS = Path(tempfile.gettempdir()) / "warhammer-coach-drafts"`. Remove `DATA_DIR` and its two helpers.
- `pdf_to_text.py`: writes to `DRAFTS / folder / name.txt`. Then it prints where the draft is and the command that uploads it, with both names in double quotes: `tools/rules.py put "<draft>" "core-rules/<name>.txt"`.
- `extract_datasheet.py`: writes `.md` instead of `.txt` to `DRAFTS / faction / "datasheets"`, or `DRAFTS / "unsorted"`; `--out` still wins. In front of the text goes a header, one key per line between two lines `---`: `edition: 11`, `source: photos of the owner's printed datasheet`, `read:` with today's date, `status: unverified`, `photos:` with the names of the photos without extension, separated by `, `. Print the same upload command.
- `README.md`: the privacy note and the data section. The files live in the owner's own private storage, read with the owner's own sign-in; nobody else can open them. Name `COACH_LIBRARY`, the settings file and `WH_DATA` (a folder, for tests). Remove the folder list and the sentence "never uploaded".

Keep the style of each file. Do not touch how photos are read.
