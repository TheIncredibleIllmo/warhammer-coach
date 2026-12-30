---
role: tester
level: 2
edit: API/tests/Api.IntegrationTests/RolledPlaceTests.cs
read: API/tests/Api.IntegrationTests/PlaceTests.cs, API/tests/Api.IntegrationTests/ApiFixture.cs, API/src/Api/Features/Lessons/AttackSteps.cs, API/src/Api/Features/Armies/PracticeArmy.cs
verify: cd API && dotnet build > ../.gemma/rp.log 2>&1 && dotnet test --project tests/Api.IntegrationTests --no-build >> ../.gemma/rp.log 2>&1 && git diff --quiet -- src openapi && grep -q "RolledPlaceTests" tests/Api.IntegrationTests/RolledPlaceTests.cs || { grep -E "error|^failed|Assert|Expected|Actual" ../.gemma/rp.log; exit 1; }
---
A player may leave a lesson halfway and go on later. The lesson then rolls the same dice again from the saved `seed`. For weapons with a fixed number of attacks this is tested in `PlaceTests.cs`. Test it for a weapon whose attacks are rolled, on the real database, in one new file `RolledPlaceTests.cs`.

Use the lesson `shoot` with Iron Walker, its weapon Fire Spout and the target Line Squad.

1. Save a place after the step about the number of attacks. Open the lesson again without naming units: the units, the weapon, the place and every die of every step are the same, damage dice included.
2. The same place in Spanish has the same dice and the same step, with Spanish texts.
3. Choose another target: the lesson starts at its first step.
4. The step about the number of attacks has a roll without a number to reach (`target` is `null` in the JSON itself, not only in the C# type).

The test classes share nothing with each other, and each test cleans up the place it saved. Two or three tests are enough. Do not copy helpers of `PlaceTests.cs` that you do not need.

If a test finds a real fault in the app, do not change the app: say so in your answer.
