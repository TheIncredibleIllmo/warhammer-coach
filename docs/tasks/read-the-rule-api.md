---
role: implementer
edit: API/src/Api/Features/Rules/RuleBook.cs, API/src/Api/Features/Armies/ArmyFolder.cs
read: API/tests/Api.UnitTests/RuleBookTests.cs, API/src/Api/Features/Rules/GetRule.cs, API/src/Api/Common/Result.cs
verify: cd API && dotnet build && dotnet test --project tests/Api.UnitTests --filter-class "*RuleBookTests" --filter-class "*ArmyTests" --filter-class "*ArchitectureTests"
---
Under each step of a lesson the app names a section of the core rules. The player wants to read it there. Fill in `RuleBook`. Do not change a test, a record or a route. The tests hold an invented rulebook in the shape of the real files.

`Read(section)`
- Only two digits, a dot and two digits is a section. Everything else is `Missing`.
- The files are `core-rules/[1-9]-*.txt` in the folder that `ArmyFolder` uses. Let both share how they find it: one internal static method in `ArmyFolder`.
- Files in order of name, first hit wins. No folder, no file or a file that cannot be read is `Missing`, never an exception.

`Find(text, section)`
- A heading is a line that ends in the section, perhaps followed by a cost such as ` 1CP` or a control character. The words before it are the title and have no lowercase letters. A line in the list of contents starts with `▪` or `►` and is not a heading.
- The title: without a step number and without control characters in front. "2 TEA BREAK" is "Tea break". A name in square brackets stays as printed.
- The section ends at the next heading of any section, or at the end of the text.
- Leave out empty lines, lines with only a number (page numbers) and lines like `[PDF page 8]`.
- Join the lines of a paragraph with a space. A new paragraph starts at `▪`, `▫`, `►` or `•` (a mark alone on its line belongs to the next line), at a numbered point ("1. Pour:"), at a label in capitals with a colon ("WHEN:"), and at a line in capitals only, which is a paragraph of its own.

Use `[GeneratedRegex]` like the other readers. Keep it short: at most 3 parameters per function.
