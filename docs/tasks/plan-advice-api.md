---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/ArmyPlan.cs, API/tests/Api.UnitTests/ArmyPlanTests.cs
read: API/src/Api/Features/Armies/GetPlan.cs, API/src/Api/Features/Armies/Unit.cs, docs/wording.md, docs/spanish.md
verify: cd API && grep -q "Your best unit for this is" tests/Api.UnitTests/ArmyPlanTests.cs && grep -q "Get close first" tests/Api.UnitTests/ArmyPlanTests.cs && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests
---
The plan gives advice that does not fit the unit. Write the failing tests first, with invented units.

1. **Short guns.** A unit with the role Shoot is told to find a place with a good view. That is wrong when its guns barely reach. When the carried gun that does the most damage to `UnitGuide.ArmoredSquad` has a range of 12" or less, the advice is instead: "Its guns only reach 12\". Get close first, in a transport or behind terrain, and then shoot." with the real range. Spanish: "Sus armas solo alcanzan 12\". Primero acércate, en un transporte o detrás del terreno, y luego dispara."
2. **The crowd and vehicle checks** add up all units, as if all could attack at once. Keep the sum and when it is enough, and add one sentence that names the best unit and its own number: "Your best unit for this is Flame Squad: about 7 on its own." Spanish: "Tu mejor unidad para esto es Flame Squad: unos 7 por sí sola." Round as the sum is rounded. Leave the sentence out when the best number rounds to 0. When two units are equal, take the first of the list.
3. OC in the reason of the role Hold is explained: "5 models with OC 2 count 10 on an objective. OC is how much each model counts there." Spanish: "OC es cuánto cuenta cada miniatura ahí."

"die" is never used, always "dice". Do not change roles, limits or other texts.
