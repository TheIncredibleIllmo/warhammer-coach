---
role: implementer
level: 2
tool: codex
edit: API/src/Api/Common/Library.cs, API/src/Api/Common/LibrarySources.cs
read: API/tests/Api.UnitTests/LibraryTests.cs, API/src/Api/Common/Result.cs, API/src/Api/Program.cs, API/AGENTS.md
verify: cd API && dotnet build src/Api -warnaserror && dotnet test --project tests/Api.UnitTests --filter-class "*LibraryTests" --minimum-expected-tests 14
---
All rules texts and maps now live in a private Azure Blob container. `Library` is the only reader. The types are there as stubs; `LibraryTests.cs` is the contract, do not change it. `ArmyFolder` and `RuleBook` already use it: leave them alone.

**`Library`**
- `ReadAsync` keeps the texts (`.txt`, `.md`, `.json`, not under `archive/`) in memory. At most once a minute it lists the source and reads only files whose version changed, a few at a time.
- A Markdown or text file that starts with a line `---` loses everything up to the next such line. Without an end it stays whole.
- One refresh at a time; callers wait for it together. A caller that cancels leaves alone, the refresh goes on for the others.
- Source away: keep what is there, log a warning without file names or content, try again after a minute. One unreadable file keeps its old text and is tried again at the next look.
- `OpenAsync` asks the source only for a name that is in the last list and not under `archive/`; else `Missing`. Files opened this way are not kept.

**`FolderSource`**: names relative with `/`, version from time and length. Never outside the folder. No folder, or an empty name: empty.

**`BlobSource`**: `Azure.Storage.Blobs`, container `library` of `https://<account>.blob.core.windows.net`, with `AzureCliCredential`. The version is the ETag. Catch `RequestFailedException`, `AuthenticationFailedException` and the exceptions of a lost network, and return an `Unreadable` error. A short timeout: without internet the first page must not wait longer than about ten seconds.

Remove both `#pragma` lines. No exception of our own, at most three parameters.
