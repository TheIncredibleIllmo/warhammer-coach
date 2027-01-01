#!/usr/bin/env python3
"""Check the words the player reads: tools/wording.py <file or folder>... [--list]

Reads T("English", "Spanish") pairs in C#, UI/src/i18n/en.ts and es.ts, and the library's .json notes.
The rules are in docs/wording.md. It finds what a machine can find; a person still reads every text aloud.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LONGEST = 20  # words in one sentence
SKIP = ("bin", "obj", "node_modules")
IN_A_FOLDER = ("*.cs", "en.ts", "es.ts", "army-notes*.json", "battlefield*.json")
# "die" as a verb follows a plural noun or one of these words. "this die" is a noun again.
VERB = "".join(rf"(?<!\b{word} )" for word in ("they", "you", "can", "may", "must", "will", "could", "would", "should", "might", "to", "who", "not", "never", "people"))
BANNED = {
    "en": [
        (rf"{VERB}(?<!s )\bdie\b|\bthis die\b", 'say "dice", also for one'),
        (r"\b\d+ (?:better|worse|harder|easier)\b", 'say what to add: "add 1 to the roll"'),
        (r"\bwould (?:lose|otherwise)\b", "say what happens, not what would have happened"),
    ],
    "es": [
        (r"\b(?:impacta\w*|hier\w*) con \d menos\b", 'di qué sumar: "suma 1 a la tirada"'),
        (r"\b(?:perdería|recibiría)\w*\b", "di lo que pasa, no lo que habría pasado"),
        (r"\b(?:vosotros|vuestr\w+|coged?|ordenador)\b", "no es español de México"),
    ],
}
STRING = re.compile(r'(\$?)"')


def literal(text, at):
    """Read a C# string at `at`. Returns the text with every {placeholder} as it is, and where it ends."""
    start = STRING.match(text, at)
    if not start:
        return None
    filled, at, out = start[1] == "$", start.end(), []
    while text[at] != '"':
        if text[at] == "\\":
            out.append({"n": " ", "t": " "}.get(text[at + 1], text[at + 1]))
            at += 2
        elif filled and text[at] == "{" and text[at + 1] != "{":
            depth, begin, quoted = 0, at, False
            while True:
                if text[at] == '"':
                    quoted = not quoted
                elif not quoted:
                    depth += (text[at] == "{") - (text[at] == "}")
                at += 1
                if depth == 0:
                    break
            out.append(re.sub(r"\s", "", text[begin:at]))
        else:
            out.append(text[at])
            at += 1
    return "".join(out), at + 1


def pairs_cs(text):
    for call in re.finditer(r"\bT\(\s*", text):
        english = literal(text, call.end())
        comma = english and re.compile(r"\s*,\s*").match(text, english[1])
        spanish = comma and literal(text, comma.end())
        if spanish:
            yield text.count("\n", 0, call.start()) + 1, english[0], spanish[0]


def texts_ts(text):
    for found in re.finditer(r"""'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\]|\\.)*)`|"((?:[^"\\\n]|\\.)*)\"""", text):
        # A key stands after { or , and before a colon. The first text of a choice (a ? 'x' : 'y') does not.
        if text[: found.start()].rstrip()[-1:] in ("", "{", ",") and re.compile(r"\s*:").match(text, found.end()):
            continue
        yield text.count("\n", 0, found.start()) + 1, re.sub(r"\$(\{[^}]*\})", r"\1", found[1] or found[2] or found[3] or "")


def texts_json(value, path=""):
    if isinstance(value, str):
        if path.split(".")[-1].split("[")[0] in ("text", "does", "moment", "tip", "why", "means", "note", "near", "far", "what", "when", "result") or ".abilities." in path:
            yield path.lstrip("."), value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from texts_json(child, f"{path}.{key}")
    elif isinstance(value, list):
        for number, child in enumerate(value):
            yield from texts_json(child, f"{path}[{number}]")


def read(path):
    """Every text as (place, language, text), and every pair as (place, English, Spanish)."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".cs":
        pairs = list(pairs_cs(text))
        return [t for line, en, es in pairs for t in ((line, "en", en), (line, "es", es))], pairs
    language = "es" if re.search(r"(^|\.)es$", path.stem) else "en"
    if path.suffix == ".json":
        return [(place, language, t) for place, t in texts_json(json.loads(text))], []
    return [(line, language, t) for line, t in texts_ts(text)], []


def problems(language, text):
    plain = re.sub(r"\{[^{}]*\}", "X", text)
    for pattern, advice in BANNED[language]:
        if found := re.search(pattern, plain, re.IGNORECASE):
            yield f'"{found[0]}": {advice}'
    for sentence in re.split(r"(?<=[.!?:;])\s+", plain):
        if (words := len(sentence.split())) > LONGEST:
            yield f"{words} words in one sentence, at most {LONGEST}"


def numbers(text):
    return sorted(re.findall(r"\d+", re.sub(r"\{[^{}]*\}", "", text)))


def missing_values(text, other):
    """Values shown in one language, such as {count} or unit.Move, that the other one does not use at all."""
    shown, used = (re.sub(r'"[^"]*"', "", " ".join(re.findall(r"\{[^{}]*\}", t))) for t in (text, other))
    names = re.findall(r"\{(\w+)(?::\w+)?\}", shown) + re.findall(r"\b[a-z]\w*(?:\.\w+)+", shown)
    return set(names) - set(re.findall(r"\w+", used)) - set(re.findall(r"\b[a-z]\w*(?:\.\w+)+", used))


def check(path):
    texts, pairs = read(path)
    for place, language, text in texts:
        for problem in problems(language, text):
            yield f"{path}:{place} [{language}] {problem}\n    {text}"
    for place, english, spanish in pairs:
        if numbers(english) != numbers(spanish):
            yield f"{path}:{place} the two languages have different numbers\n    {english}\n    {spanish}"
        elif missing_values(english, spanish) or missing_values(spanish, english):
            yield f"{path}:{place} the two languages show different values\n    {english}\n    {spanish}"


def files_in(path):
    """The file itself, or every file with texts in a folder."""
    found = sorted({f for name in IN_A_FOLDER for f in path.rglob(name)}) if path.is_dir() else [path]
    return [f for f in found if not set(f.parts) & set(SKIP)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--list", action="store_true", help="print every text instead of checking it")
    args = parser.parse_args()
    files = [f for path in args.paths for f in files_in(path)]
    if args.list:
        for path in files:
            for place, language, text in read(path)[0]:
                print(f"{path}:{place} [{language}] {text}")
        return 0
    found = [line for path in files for line in check(path)]
    print("\n".join(found) if found else f"{len(files)} files: nothing to report")
    return 1 if found else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
