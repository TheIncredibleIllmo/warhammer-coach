#!/usr/bin/env python3
"""Prepare a canary task, or check what its tests cannot see. Run from the shared folder of a copy.

    docs/canaries/fixtures.py setup <name>
    docs/canaries/fixtures.py check <name>
"""
import re
import subprocess
import sys
from pathlib import Path

REPOSITORY = Path("API/src/Api/Features/Training/TrainingRepository.cs")
STRATAGEMS = Path("API/src/Api/Features/Stratagems/ListStratagems.cs")
SHEET = Path("extractor/extract_datasheet.py")
LINE_TESTS = Path("extractor/tests/test_lines.py")

ENDPOINT_TESTS = '''using Api.Common;
using Api.Features.Stratagems;
using Xunit;

namespace Api.UnitTests;

public class GetStratagemTests
{
    [Fact]
    public void Finds_a_stratagem_by_its_id() =>
        Assert.Equal("Command Re-roll", GetStratagem.Find("command-reroll").Must().Name);

    [Theory]
    [InlineData("no-such-id")]
    [InlineData("Command-Reroll")]
    [InlineData(" ")]
    public void An_unknown_id_is_not_found(string id) =>
        Assert.Equal(ErrorKind.NotFound, GetStratagem.Find(id).MustFail().Kind);

    [Fact]
    public void The_message_is_in_the_language_of_the_player()
    {
        var messages = Helpers.Languages.Select(l => Helpers.In(l, () => GetStratagem.Find("no-such-id").MustFail().Message));
        Assert.Equal(2, messages.Distinct().Count());
    }
}
'''

FAST = '''        await db.CardRecords
            .Where(r => r.PlayerId == Player.LocalId)
            .Select(r => new CardMemory(r.CardKey, r.Box, r.Misses, r.DueAt))
            .ToListAsync(ct);'''
SLOW = '''        [.. (await db.CardRecords.ToListAsync(ct))
            .Where(r => r.PlayerId == Player.LocalId)
            .Select(r => new CardMemory(r.CardKey, r.Box, r.Misses, r.DueAt))];'''

# Bugs that good tests of tidy() must catch: the old text, and the broken one.
BUGS = [("[i°]", "[i]"), ("[i°]", "[°]"), ("(?<=\\d)[i°]", "[i°]"), (""".replace('"R.', '" R.')""", "")]


def replace(file, old, new):
    text = file.read_text()
    if text.count(old) != 1:
        sys.exit(f"{file}: expected exactly once: {old}")
    file.write_text(text.replace(old, new))


def setup_endpoint():
    Path("API/tests/Api.UnitTests/GetStratagemTests.cs").write_text(ENDPOINT_TESTS)


def setup_query():
    replace(REPOSITORY, FAST, SLOW)


def setup_edge_test():
    LINE_TESTS.unlink()


def setup_broken_build():
    replace(STRATAGEMS, "Select(u => u.Name)", "Select(u => u.Title)")
    replace(STRATAGEMS, "|| units.Count > 0", "|| units.Count > 100")


def check_query():
    """Filter and choose the columns in the database, before the rows are read."""
    body = REPOSITORY.read_text().split("ListMemoriesAsync(CancellationToken ct) =>")[-1]
    if not re.search(r"\.Where\(.*\.Select\(.*\.ToListAsync\(", body, re.S) or "AsEnumerable" in body:
        sys.exit("ListMemoriesAsync still reads more from the database than it needs.")


def check_edge_test():
    """The tests pass on the good code and fail on every planted bug."""
    good = SHEET.read_text()
    run = [sys.executable, "-B", "-m", "unittest", "tests/test_lines.py"]
    if subprocess.run(run, cwd="extractor", capture_output=True).returncode:
        sys.exit("The new tests fail on the good code.")
    try:
        for number, (old, new) in enumerate(BUGS, 1):
            replace(SHEET, old, new)
            if not subprocess.run(run, cwd="extractor", capture_output=True).returncode:
                sys.exit(f"The tests miss planted bug {number} of {len(BUGS)} in tidy().")
            SHEET.write_text(good)
    finally:
        SHEET.write_text(good)


if __name__ == "__main__":
    globals()["_".join(sys.argv[1:3]).replace("-", "_")]()
