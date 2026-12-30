---
name: scaffold-backend
description: Create the .NET 10 back end solution in API/ (Api, AppHost, unit tests). Use once, when API/ has no solution yet.
---

# Scaffold the back end

`templates/` next to this file built with zero warnings and passed its tests on 2026-12-29. Copy it; do not retype it.

1. Copy everything in `templates/` into `API/`, keeping paths.
2. In `API/`: `dotnet new sln -n Coach` then `dotnet sln add src/*/*.csproj tests/*/*.csproj`.
3. `dotnet build` and `dotnet test --project tests/Api.UnitTests`.
4. `Unit` and `ListUnits` are a sample slice. Keep them as the pattern for `new-slice`.
5. Add the first EF migration (`dotnet new tool-manifest`, `dotnet tool install dotnet-ef`) into `src/Api/Data/Migrations` and apply it at startup in Development only.

## Traps
- Aspire 17 dropped `Aspire.AppHost.Sdk` and `AddProject<Projects.X>`. Use `AddDotnetProject(name, path)`.
- `dotnet test` on .NET 10 needs the `global.json` runner setting.
- `YamlDotNet` is pinned in AppHost because the transitive version has a security advisory.
- Stay on EF Core 10.x; 11.x targets .NET 11.
