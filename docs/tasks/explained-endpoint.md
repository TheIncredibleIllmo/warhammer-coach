---
role: tester
level: 2
edit: API/tests/Api.IntegrationTests
read: API/src/Api/Features/Armies/GetUnit.cs, .agents/skills/write-tests/SKILL.md
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.IntegrationTests
---
`GET /army/units/{id}` now sends `explained`: every ability once, with an example. Nothing tests it over HTTP.

Add tests beside those of the army endpoints, in the same style and file if there is one:

1. `iron-walker` of the practice army: names, weapons, rule sections, and the picture of `TWIN-LINKED` (dice) as they arrive in JSON. Exactly the pictures that apply are set, the others are null.
2. The same unit with `Accept-Language: es-419` has Spanish texts and the same numbers.
3. With a rules folder in a temporary directory (see how the present tests set `Army:Folder`), an invented datasheet and an `army-notes.json` with `examples`: the example of the notes arrives, also when upper and lower case differ. A broken `army-notes.json` must not break the page.

Invented names only. If a test finds a bug in `src`, leave the test and describe the bug in your last sentence.
