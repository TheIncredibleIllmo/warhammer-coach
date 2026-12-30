---
name: ef-query
description: Write or optimise EF Core queries, indexes and migrations for PostgreSQL. Use for any repository method or schema change.
---

# EF Core

## Reads
- `AsNoTracking()` then `Select` into the DTO. Do not load entities to map them.
- Filter and page in the database. Order by a unique key last so pages are stable.
- Related data: project it. If you must `Include` two collections, use `AsSplitQuery()`.
- Not found is a `Result` error, not null. Use `SingleOrDefaultAsync`, never `SingleAsync` or `FirstAsync`: they throw.
- Existence: `AnyAsync`, not `CountAsync() > 0`.
- Case-insensitive search: `EF.Functions.ILike`, escaping `%` and `_` from user input.

## Writes
- Bulk changes: `ExecuteUpdateAsync` / `ExecuteDeleteAsync`.
- One `SaveChangesAsync` per use case.
- Reading a value, changing it and saving loses updates when two requests overlap. Player changes go through `ChangePlayerAsync`, which locks the row.

## Schema
- Configure with `IEntityTypeConfiguration<T>`: max lengths, required, unique constraints.
- Index the columns the query filters and sorts on, for example `(Faction, Name)`.
- Create migrations with `dotnet ef migrations add <Name>`. Never edit `*.Designer.cs` or the model snapshot by hand.

## Check
Log the SQL (`Microsoft.EntityFrameworkCore.Database.Command` at Information) and confirm one query, only the needed columns, and no client-side filtering.
