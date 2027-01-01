---
role: implementer
level: 2
edit: API/src/Api/Features/Armies/SwapAdvice.cs
read: API/src/Api/Features/Armies/GetSwaps.cs, API/tests/Api.UnitTests/SwapAdviceTests.cs, API/src/Api/Features/Armies/UnitGuide.cs, API/src/Api/Features/Armies/Unit.cs, docs/decisions/improve-list.md
verify: cd API && dotnet build -warnaserror && dotnet test --project tests/Api.UnitTests --no-build
---
`SwapAdvice.For` tells a player which weapon swaps their datasheets allow and their free points pay for. The types, the endpoint and the tests are ready. Change none of them.

**Rules** stand in `unit.Sheet.Swaps`, one string each, options on lines that start with `-`. Read only these, ignore case, leave out the rest:
| Printed | Models that may change |
| :--- | :--- |
| `The X can have their OLD replaced with one of the following:` | 1, the leader. Price unknown |
| `Any number of X models can each have their OLD replaced with 1 NEW.` | all, but not the leader when the unit has a rule of the first kind |
| `For every N models in this unit, 1 X model can have their OLD replaced with one of the following` | models / N |
| `This model's OLD can be replaced with 1 NEW.` | 1 |
| `This model can be equipped with 1 NEW.` | 1, nothing is taken off |

An option is `1 NEW`, or `1 A and 1 B (note)`: drop the first "1 " and the note, and count the damage of both.

**What is carried now:** no option of that rule is carried: from OLD. Exactly one, in every slot: from that one to OLD or to another option. Anything else: no idea.

**Weapons** come from `unit.Sheet.Weapons`. Names before " - " are profiles of one weapon: take the best one for each target. Skip a swap with an unknown weapon, or between shooting and fighting.

**Price:** section `## <unit> weapon options` of the text, lines `NAME: 5 each, ...`, `NAME: 10`, `NAME: no cost`. OLD costs 0. The price of a swap is new minus old, for all models. One of them unknown: null, and 1 model. No limit known: 1 model.

**Order:** known prices first, then the biggest gain as a share of the target's wounds. Leave out what makes nothing better after rounding, and doubles. At most five.

At most 3 parameters for each function, small private records, no exceptions.
