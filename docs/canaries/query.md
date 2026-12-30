---
role: implementer
level: 2
at: API=881903b, UI=a08a393, extractor=3f9261c
setup: docs/canaries/fixtures.py setup query
edit: API/src/Api/Features/Training/TrainingRepository.cs
read: API/src/Api/Features/Training/TrainingRepository.cs, .agents/skills/ef-query/SKILL.md
verify: docs/canaries/fixtures.py check query && cd API && dotnet build -warnaserror && dotnet test --project tests/Api.IntegrationTests
---
`TrainingRepository.ListMemoriesAsync` is slow: it reads every column of every record, of all players, and throws most of it away afterwards.

Let the database filter by the player and choose the four columns. The answer stays the same, and so does the signature. Change nothing else.
