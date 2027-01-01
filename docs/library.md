# The library

Every rules text, photo and map of the owner, in one private place. It holds copyrighted material, so nothing from it enters a repo, a task, a mock or a test.

| What | Where |
| :--- | :--- |
| The files | Azure Blob Storage, container `library`. Private: no anonymous access and no account keys, only the owner's own sign-in |
| How it is made | [`infra/terraform`](../infra/terraform/README.md) |
| Its address | `~/.config/warhammer-coach/library.json`: `{"account": "<name>"}`, or the variable `COACH_LIBRARY` |
| Who reads it | `tools/rules.py`, the extractor's `ask.py`, and the class `Library` in the API. None keeps a copy on disk |

## On a new computer
1. Install the Azure CLI and run `az login`.
2. Write the settings file.
3. `tools/rules.py list` shows the files.

## Scan a card
```bash
cd extractor
python3 scan.py card.png --name core-rules/6-cards.md --source "the owner's printed card"
python3 scan.py --check <the draft it printed>
```
The first command reads the photo twice and writes a draft. The second shows each line with a number and asks you: Enter keeps it, a new text replaces it, `-` drops it. After that it prints the command that uploads the text. A number that only one reading saw is marked `CHECK`, and the program never fills it in.

## Change a text
```bash
tools/rules.py cat space-marines/5a-points.md > "$TMPDIR/points.md"   # edit it there
tools/rules.py list space-marines/5a-points.md                         # shows its version
tools/rules.py put "$TMPDIR/points.md" space-marines/5a-points.md --over '<version>'
tools/rules.py check --save
```
`put` refuses when somebody changed the file since. Old versions stay, and a deleted file can be brought back for 30 days.

## Format
`.md` for everything read from photos, cards, the app or a site: headings help both the code and the agents find a section. `.txt` only for raw PDF text, which has no structure to mark. Both start with a header:
```
---
edition: 11
source: the owner's printed codex
read: 2026-12-31
status: complete
photos: IMG_0001, IMG_0002
checked: what it was compared with, and when
---
```
`status` is `complete`, `cut off` or `unverified`. `photos` and `checked` are optional.

`tools/rules.py check` fails when a text is not 11th edition or has no source, when a photo became no text, or when a text names a missing photo. `--save` writes `register.md`: which photo became which text, and what is not complete.

Folders: `core-rules/`, one folder for each faction, `opponents/<faction>/` for the enemy armies (`datasheets/*.md` and one list in `army-lists/`, never read as the player's own), `terrain-layouts/`, `photos/`, `sources/` for the original PDFs, and `archive/` for old versions, which nobody reads.

Datasheet photos are named `DATASHEET_<sheet>-<n>`, and their texts list them in `photos:`. The two rules PDFs are in `sources/`.
