---
role: tester
level: 1
edit: API/tests/Api.UnitTests/NearTests.cs
read: API/tests/Api.UnitTests/CriticalTests.cs
verify: cd API && test -f tests/Api.UnitTests/NearTests.cs && dotnet build -warnaserror > ../.gemma/near.log 2>&1 && dotnet test --project tests/Api.UnitTests --no-build --filter-class "*NearTests" >> ../.gemma/near.log 2>&1 || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/near.log; exit 1; }
---
Create one new file, `API/tests/Api.UnitTests/NearTests.cs`, with exactly this content:

```
using Api.Features.Lessons;
using Xunit;

namespace Api.UnitTests;

public sealed class NearTests
{
    [Fact]
    public void The_answer_stands_among_its_neighbours_in_order() =>
        Assert.Equal(["3", "5", "7"], Say.Near(5, 7, 3));

    [Fact]
    public void A_number_is_offered_once() =>
        Assert.Equal(["4", "6"], Say.Near(4, 6, 4, 6));

    [Fact]
    public void A_number_below_zero_is_never_offered() =>
        Assert.Equal(["0", "1"], Say.Near(1, -1, 0));
}
```

Change no other file.
