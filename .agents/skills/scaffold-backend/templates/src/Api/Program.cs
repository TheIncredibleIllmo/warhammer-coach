using Api.Data;
using Api.Features.Units;
using FluentValidation;

var builder = WebApplication.CreateBuilder(args);

builder.AddNpgsqlDbContext<AppDbContext>("coachdb");
builder.Services.AddValidatorsFromAssemblyContaining<Program>();
builder.Services.AddProblemDetails();
builder.Services.AddScoped<IUnitRepository, UnitRepository>();

var app = builder.Build();

app.UseExceptionHandler();
ListUnits.Map(app);

app.Run();

public partial class Program;
