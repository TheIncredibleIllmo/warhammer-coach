---
role: implementer
level: 2
edit: tools/rules.py, tools/test_rules.py
read: tools/repos.py, tools/test_stack.py
verify: python3 -m unittest discover -s tools -p "test_rules.py" && python3 -m py_compile tools/rules.py && ! grep -nE "fcntl|tailnet|\.ts\.net" tools/rules.py
---
The owner's rules texts live in one folder on the Mac, the master. The Windows PC needs the same files. Write `tools/rules.py`, standard library only, Python 3.12+, and it must also run on Windows (no `fcntl`, no shell).

The folder is `$COACH_RULES` when set, otherwise `Downloads/40k-core-rules-text` in the home folder. One function `folder()` says so.

Commands:
- `pack <file.zip>`: every file of the folder with relative paths with `/`, plus `manifest.json`: `{"made": "<UTC ISO time>", "files": {"path": "sha256"}}`. Skip `.DS_Store` and names containing `.bak`. A missing or empty folder is an error.
- `send <device>`: pack to a temporary folder as `40k-core-rules-text.zip`, then run `[tailscale, "file", "cp", zip, device + ":"]`. `tailscale` is `shutil.which("tailscale")` or `/Applications/Tailscale.app/Contents/MacOS/Tailscale`. Pass on its error and exit code.
- `unpack`: the newest package by `made` among `40k-core-rules-text*.zip` in the home folder's `Downloads` (Windows adds ` (1)`). Do nothing when the folder already holds that `made` or a newer one, kept in `.version` in the folder. No package: say so, exit 0.
- `status`: folder, number of files, `made`.

`unpack` is safe: check every hash before anything changes; refuse absolute paths, drive letters and `..`; a broken package is ignored with a message. Files that the last package brought and the new one lacks are removed; files the owner added on that computer stay. Changed files are replaced one by one through a temporary file. `pack` leaves out `.version`.

On the master, `unpack` must never run over newer work: refuse when the folder has files but no `.version`, unless `--replace` is given.

Tests: invented content, temporary folders, a fake `tailscale`. Cover each rule above.
