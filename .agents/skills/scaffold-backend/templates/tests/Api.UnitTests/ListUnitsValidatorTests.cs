using Api.Features.Units;
using Xunit;

namespace Api.UnitTests;

public sealed class ListUnitsValidatorTests
{
    private readonly ListUnits.Validator _validator = new();

    [Theory]
    [InlineData("", 1, 20)]
    [InlineData("custodes", 0, 20)]
    [InlineData("custodes", 1, 101)]
    public void Rejects_invalid_requests(string faction, int page, int pageSize)
    {
        var result = _validator.Validate(new ListUnits.Request(faction, page, pageSize));

        Assert.False(result.IsValid);
    }
}
