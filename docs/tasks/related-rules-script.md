---
role: implementer
level: 2
edit: extractor/related.py, extractor/common.py, extractor/README.md
read: extractor/tests/test_related.py, extractor/tests/test_library.py, extractor/ask.py, extractor/AGENTS.md
verify: cd extractor && python3 -m unittest discover tests
---
A new script `extractor/related.py` finds, for each explanation the app shows, up to three sections of the core rules. The failing tests in `tests/test_related.py` are the contract; do not change them.

- `sections(folder)`: section number to text, from `core-rules/` (`.txt` and `.md`). A heading is a line without lower case letters that ends in a number like `01.02`, sometimes followed by `1CP`. Lines that start with `▪` or `►`, page numbers and `[PDF page 3]` are not part of any section. The text starts with the title.
- `explanations(folder, notes="army-notes.json")`: name to text, from every file of that name below the folder: `abilities` (name to plain words) and `stratagems` (`name`, `does`, `moment`).
- `Matcher(embed, minimum)` and `relate(explanations, sections, matcher)`: cosine similarity, best first, at most 3, nothing below `minimum`, no entry without a link.
- `hits(related, pairs)`: how many `[name, section]` pairs are linked.
- The real `embed` asks Ollama (`/api/embed`, model `embeddinggemma`, variable `WH_EMBED_MODEL`), in batches, with the same error texts as `common.ollama`.
- Command line: writes `{"edition": 11, "related": {...}}` to `DRAFTS/related.json` and prints `upload_command(draft, "space-marines/related.json")`. Options: `--minimum` (default 0.45), `--check <pairs.json>` prints "N of M", `--notes <file name>`. It never uploads by itself and prints no rules text.
- `common.library()` also needs `.json` files here. Give it a `patterns` argument whose default is what it downloads today.

Standard library only, at most 3 parameters per function. Add two lines to the README.
