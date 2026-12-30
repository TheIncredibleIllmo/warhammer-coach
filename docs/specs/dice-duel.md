# Dice duel

The player sees one attack, guesses how many wounds get through, and then the dice are rolled. It teaches the whole attack sequence and a feel for the odds.

## Rules
- Every attack that hits, then wounds, then is not saved, is one wound through. Damage is ignored in this version.
- Needed rolls come from `HitDeck.Needed` (no cover), `WoundDeck.Needed` and `SaveDeck.Needed`. Do not write them again.
- Chance to reach a needed roll `n` on a D6 is `(7 - n) / 6`. When no save is possible, every wound gets through.
- Average = attacks × hit chance × wound chance × chance the save fails.
- A guess is close when it is within 1 of the average. Close earns 15 XP, otherwise 5. The streak does not change.

## API
In `API/src/Api/Features/Training/`.

**`Duel.cs`**
- `sealed record Duel(string Key, int Attacks, int Skill, int Strength, int Toughness, SaveDeck.SaveProfile Save)`.
- `static readonly FrozenDictionary<string, Duel> All`: 12 varied matchups, 4 to 20 attacks. Key format: `duel-{attacks}-{skill}-{strength}-{toughness}-{save}-{ap}-{invulnerable or 0}`.
- `double Average()`, rounded to 1 decimal.
- `DuelRoll Roll(Random random)`. `DuelRoll` holds the hit, wound and save dice as `IReadOnlyList<int>`, and `Through`. Only hits roll to wound, only wounds roll to save.

**`GetDuel.cs`**: `GET /training/duel?after=<key>`, name `getDuel`. Never returns the duel named in `after`. Returns a random duel as `Response(string Key, IReadOnlyList<Fact> Facts, int Attacks)`. Facts, in this order: Attacks, Ballistic Skill, Strength, Toughness, Save, AP, and Invulnerable only when there is one. Format values like the existing decks (`3+`, `-1`).

**`RollDuel.cs`**: `POST /training/duel/rolls`, name `rollDuel`. `Request(string Key, int Guess)`. Validator: key not empty and at most 60 characters, guess from 0 to 40. Unknown key returns 404.
`Response(IReadOnlyList<DuelStep> Steps, int Through, double Average, bool Close, int XpEarned)`.
`DuelStep(string Name, string Needed, IReadOnlyList<int> Dice)`: three steps named `Hit`, `Wound`, `Save`. `Needed` is `3+`, or `No save`.
The XP is added to the player and saved.

**Tests**
- Unit: the average of a hand-computed duel; a duel with no possible save; `Roll` with a seeded `Random` never rolls more wound dice than hits, or more save dice than wounds, and `Through` matches the dice.
- Unit: the validator's limits.
- Integration: rolling a duel returns three steps and raises the player's XP; an unknown key is 404.

## UI
In `UI/src/features/duel/`, route `/duel`. Read the `ui-design` skill first.

**Flow**
1. Load a duel with TanStack Query (key `['duel']`). Show its facts with `FactList` on a bone card, under the title "How many wounds get through?".
2. The player picks a guess with a range input from 0 to the number of attacks. The label is "Your guess" and the number is shown large. The button is "Roll the dice".
3. After the roll, show the three steps in order. Each has its name, what was needed, and its dice as `DieFace`. A die that reached the needed roll and one that did not must differ in more than colour. For saves, the successful die is a good save for the defender.
4. Below: "{through} got through. The average is {average}." Then "Close call! 15 XP" or "Not close this time. 5 XP". The button "Next duel" loads another one, passing the current key as `after`, and resets the guess.

**State**: the duel and the roll are TanStack Query data (a query and a mutation). The guess is `useState`. No Redux.

**Parts**
- `DiceStep.tsx` with stories: mixed results, no dice ("No dice to roll"), no save possible.
- `DuelPage.tsx`: loading, error with retry, and a failed roll that can be tried again.
- Route file `src/routes/duel.tsx`. A "Duel" link in the header before "Train".
- MSW handlers and data for both endpoints.
- A `Duel` page story in `src/app/App.stories.tsx` with one test that guesses and rolls, and one integration test in `src/app/app.test.tsx`.
