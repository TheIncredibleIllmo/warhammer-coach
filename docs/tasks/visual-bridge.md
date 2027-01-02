---
role: implementer
level: 2
edit: extractor/visual/server.py, extractor/tests/test_visual_server.py
read: extractor/visual/API.md, extractor/common.py, extractor/pdf_to_text.py, extractor/scan.py, extractor/extract_datasheet.py, extractor/ask.py
verify: cd extractor && python3 -m unittest discover tests -p test_visual_server.py
---
Build the API in `extractor/visual/API.md`, exactly as written there: `server.py` with the standard library only, bound to `127.0.0.1:8765`. Read the argument lists from the scripts, and do not change them.

Write the tests first, in `tests/test_visual_server.py`, and make them fail before the code exists. Cover: `GET /api/actions` lists the five actions with their fields; `POST /api/run` builds the argument list for each action; a missing required field, an unknown action, a missing path and a bad choice each give 400 with `error`; the script runs through `subprocess.run` with a list, never a shell. Mock `subprocess.run` in every test: no test may call Ollama or read a real rulebook. Use temporary folders with empty files.

At most three parameters per function. No game text, no photos, no PDFs in the repo or in a test.
