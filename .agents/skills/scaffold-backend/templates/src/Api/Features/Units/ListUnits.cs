using Api.Common;
using Api.Data;
using FluentValidation;
using Microsoft.AspNetCore.Http.HttpResults;
using Microsoft.EntityFrameworkCore;

namespace Api.Features.Units;

public static class ListUnits
{
    public sealed record Request(string Faction, int Page = 1, int PageSize = 20);

    public sealed record Response(int Id, string Name);

    public sealed class Validator : AbstractValidator<Request>
    {
        public Validator()
        {
            RuleFor(r => r.Faction).NotEmpty().MaximumLength(50);
            RuleFor(r => r.Page).GreaterThan(0);
            RuleFor(r => r.PageSize).InclusiveBetween(1, 100);
        }
    }

    public static void Map(IEndpointRouteBuilder app) =>
        app.MapGet("/units", Handle).AddEndpointFilter<ValidationFilter<Request>>();

    private static async Task<Ok<IReadOnlyList<Response>>> Handle(
        [AsParameters] Request request, IUnitRepository units, CancellationToken ct) =>
        TypedResults.Ok(await units.ListAsync(request, ct));
}
