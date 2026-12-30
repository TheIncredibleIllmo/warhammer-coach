---
name: wh40k-rules
description: Answer Warhammer 40,000 rules and datasheet questions from the local rules text. Use for any question about rules, phases, stratagems, units, weapons or stats.
---

# Warhammer 40,000 rules lookup

From the repository root, run:

    python3 extractor/ask.py "<the question>"

For a faction question, add `--faction space-marines`, `--faction custodes` or `--faction imperial-knights`.

- Include the unit or rule name in the question, because each run stands alone.
- Report the script's answer and the source file or page it names.
- If the script finds nothing, say so. Do not fill the gap from memory.
