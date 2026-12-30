---
edit: UI/src/features/player/playerSchema.test.ts
read: UI/src/features/player/playerSchema.ts
verify: cd UI && npx biome check --write src/features/player/playerSchema.test.ts && npx tsc --noEmit && npx vitest run --project unit src/features/player/playerSchema.test.ts
---
Create a Vitest test file for `playerSchema`.

- Import `expect` and `it` from `'vitest'`, and `playerSchema` from `'./playerSchema'`.
- Start from this valid player: `{ callsign: 'Ana', faction: 'custodes', cardsPerSession: 10 }`.
- Test 1: the valid player passes `playerSchema.safeParse(...).success`.
- Test 2, using `it.each`: these changes each make it fail: `{ callsign: '   ' }`, `{ callsign: 'x'.repeat(31) }`, `{ faction: 'unknown' }`, `{ cardsPerSession: 4 }`, `{ cardsPerSession: 31 }`.
