using Microsoft.EntityFrameworkCore;

namespace Api.Data;

public sealed class Unit
{
    public int Id { get; set; }
    public required string Faction { get; set; }
    public required string Name { get; set; }
}

public sealed class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<Unit> Units => Set<Unit>();
}
