---
role: implementer
level: 2
tool: codex
edit: tools/rules.py
read: tools/test_rules.py, tools/test_rules_header.py
verify: cd tools && python3 -m unittest test_rules
---
The rules texts, photos and maps now live in one private Azure Blob container, `library`, and nowhere else. Rewrite `tools/rules.py` as a thin tool over the Azure CLI. `tools/test_rules.py` is the contract; do not change it. Everything about zip packages, Tailscale and the local folder goes away.

- Commands: `list [prefix]`, `cat <name>`, `put <file> <name> [--over <version>]`, `check [--save]`. Errors go to stderr in one plain sentence, with exit code 1.
- One function runs every call: `az storage blob <verb>` with `--account-name`, `--auth-mode login`, `--only-show-errors`, captured as text. Use long flags. `list` passes `--num-results "*"`.
- The account comes from `COACH_LIBRARY`, else from `~/.config/warhammer-coach/library.json`.
- Names: keep the rules of today's `path_parts`.
- `put` without `--over` sends `--if-none-match "*"`. With it, `--overwrite` and `--if-match`. Explain both refusals in words.
- `cat` and `check` read through one temporary folder that is always deleted. `check` fetches `*.md` and `*.txt` with one `download-batch` each, side by side, and never downloads a photo.
- `check` uses `read_header` from `rules_header.py` (being written now: import it as the test file does). Needed: `edition` 11, `source`, `read`, and `status`, one of `complete`, `cut off`, `unverified`. `photos` is a list with commas, names without extension. Report every problem, not only the first.
- The register is a Markdown table: photo, text, status; then the texts that are not complete.

Standard library only, Python 3.12, Mac and Windows.
