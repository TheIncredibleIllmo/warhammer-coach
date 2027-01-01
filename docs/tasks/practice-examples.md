---
role: tester
level: 1
edit: API/tests/Api.UnitTests/PracticeExamplesTests.cs
read: API/tests/Api.UnitTests/KeywordExampleTests.cs
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --filter-class "*PracticeExamplesTests" --minimum-expected-tests 1
---
Create one new file, `API/tests/Api.UnitTests/PracticeExamplesTests.cs`. Write exactly this class, with the two `using` lines, a blank line and `namespace Api.UnitTests;` as in `KeywordExampleTests.cs`:

- `public sealed class PracticeExamplesTests`
- One method with the attribute `[Fact]`: `public void Every_core_ability_of_the_practice_army_has_an_example_in_both_languages()`
- In it: `foreach (var language in Helpers.Languages)` and inside `Helpers.In(language, () => { ... return true; });`
- In the lambda: `foreach (var unit in PracticeArmy.Army.Units)`. Get the guide with `var guide = UnitGuide.For(PracticeArmy.Army, unit.Id).Must();`
- For the guide: `Assert.All(guide.Explained.Where(e => e.Rule is not null), e => Assert.NotNull(e.Example));`
- After the loop over the units: `return true;`

Nothing else. Four spaces for each level.
