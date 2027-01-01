---
name: wh40k-rules
description: Answer Warhammer 40,000 rules and datasheet questions from the owner's rules library, 11th edition. Use for any question about rules, phases, stratagems, units, weapons or stats.
---

# Warhammer 40,000 rules lookup

From the repository root, run:

    python3 extractor/ask.py "<the question>"

For a faction question, add `--faction space-marines`, `--faction custodes` or `--faction imperial-knights`.

- Include the unit or rule name in the question, because each run stands alone.
- Report the script's answer and the source file or page it names.
- It reads the owner's private library: it needs internet and `az login`. `tools/rules.py cat <name>` prints one whole text.
- If the script finds nothing, say so. Do not fill the gap from memory.
- Dice symbols and columns get lost in the extracted text. If a number is missing or odd, look at the printed page.
- The [official online rules](https://40k-rules.warhammer-community.com/en/core-rules) carry the newest errata and win over the book. `docs/rules-check.md` lists what was checked, and against which version.
