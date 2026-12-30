"""Cut command output down to what failed. Models pay for every line they read."""
import re

ANSI = re.compile(r"\x1b\[[0-9;]*m")
SIGNS = re.compile(r"\b(?:fail(?:ed|ure)?|error|exception|expected|received|actual|assert\w*)\b|[×✗✕❯]", re.IGNORECASE)
NOISE = re.compile(r"node_modules|^\s*at |^\s*$|0 (?:error|failed|warning)|(?:failed|errors?): 0", re.IGNORECASE)


def failures_only(text, limit=2000):
    lines = [line.rstrip() for line in ANSI.sub("", text).splitlines()]
    keep = {n + after for n, line in enumerate(lines) if SIGNS.search(line) and not NOISE.search(line) for after in (0, 1)}
    chosen = dict.fromkeys(lines[n] for n in sorted(keep) if n < len(lines) and not NOISE.search(lines[n]))
    return "\n".join(chosen or lines[-15:])[:limit]
