---
role: implementer
level: 1
edit: extractor/visual/README.md
read: extractor/visual/API.md
verify: test -f extractor/visual/README.md && grep -q "127.0.0.1:8765" extractor/visual/README.md && grep -q "npm run dev" extractor/visual/README.md && grep -q "localhost:5173" extractor/visual/README.md
---
Write `extractor/visual/README.md` in English, for the owner, in plain words. Two short parts, in this order.

First, "Start the screen": 1. In the `extractor` folder run `python3 visual/server.py`; it keeps running and serves `127.0.0.1:8765`. 2. In a second Terminal run `cd visual/web`, then `npm install` once, then `npm run dev`. 3. Open http://localhost:5173 in the browser.

Second, "Stop it": press Ctrl+C in both Terminal windows.

Then one line: "Everything runs on this Mac only. Nothing is sent anywhere else."

Use the exact addresses and commands above. No other files. No headings deeper than two `#`.
