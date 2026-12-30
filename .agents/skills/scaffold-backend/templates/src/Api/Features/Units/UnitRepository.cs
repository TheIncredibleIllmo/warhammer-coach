using Api.Data;
using Microsoft.EntityFrameworkCore;

namespace Api.Features.Units;

public interface IUnitRepository
{
    Task<IReadOnlyList<ListUnits.Response>> ListAsync(ListUnits.Request request, CancellationToken ct);
}

public sealed class UnitRepository(AppDbContext db) : IUnitRepository
{
    public async Task<IReadOnlyList<ListUnits.Response>> ListAsync(ListUnits.Request request, CancellationToken ct) =>
        await db.Units
            .AsNoTracking()
            .Where(u => u.Faction == request.Faction)
            .OrderBy(u => u.Name)
            .ThenBy(u => u.Id)
            .Skip((request.Page - 1) * request.PageSize)
            .Take(request.PageSize)
            .Select(u => new ListUnits.Response(u.Id, u.Name))
            .ToListAsync(ct);
}
