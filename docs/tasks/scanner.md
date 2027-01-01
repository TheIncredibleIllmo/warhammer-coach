---
role: implementer
level: 2
edit: extractor/scan.py, extractor/common.py, extractor/extract_datasheet.py, extractor/README.md
read: extractor/tests/test_scan.py, extractor/extract_datasheet.py, extractor/common.py, extractor/AGENTS.md
verify: cd extractor && python3 -m unittest discover tests
---
The owner scans a card, and it becomes a checked text for the library. On clean cards the Mac reads nearly every word but loses single numbers, so every number is read twice and then looked at by a person. Tests in `test_scan.py` are ready: change none.

**`scan.py`**, a console command in two steps:
1. `python3 scan.py card.png --name core-rules/6-cards.md --source "the owner's printed card"` reads each image and writes a draft to `DRAFTS / name`. `--name` and `--source` are required here, `--model` as in `extract_datasheet.py`.
2. `python3 scan.py --check <draft>` shows each line with a number, one after the other. Enter keeps it, typed text replaces it, `-` drops it. Then it prints the upload command.

Functions:
- `numbers(text)`: every number with its dice, sign or plus, without the inch mark.
- `missing(first, second)`: numbers that the second text has more often, in its order.
- `read_page(image, model)`: `(stem, paragraphs, lost numbers)`. First reading: `recognise` and `paragraphs`. Second: `read_crop` of the whole image, asked to copy the text exactly and not to guess, `limit=3000`. Lost is `None` when that fails with `ValueError`.
- `draft(pages, source)` and `check(text, ask)`: pure, no files. `check` never asks about the header. A `<-- CHECK` line stays when the answer is empty, and then the text stays unverified.
- `main()`.

Import what exists from `extract_datasheet`. The header between the `---` lines is written there too: move it into `common.py` as one function for both, and keep what `extract_datasheet.py` writes the same.

`README.md`: one section beside "Extract from Photos", short: both steps, and that no number is ever filled in by the program.
