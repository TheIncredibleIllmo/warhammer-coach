"""The header on top of every text of the library: key and value, one per line."""


def read_header(text):
    lines = text.splitlines(keepends=True)

    if not lines or lines[0].strip() != "---":
        return {}, text

    parsed = {}
    for number, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return parsed, "".join(lines[number + 1:])
        elif ":" in line:
            key, _, value = line.partition(":")
            parsed[key.strip().lower()] = value.strip()

    return {}, text
