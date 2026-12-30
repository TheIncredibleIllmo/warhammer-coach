---
role: tester
level: 1
edit: UI/src/features/units/listSchema.test.ts
read: UI/src/features/units/listSchema.ts, UI/src/features/player/playerSchema.test.ts
verify: cd UI && npm run -s check && npx vitest run --project unit src/features/units/listSchema.test.ts && [ $(grep -cE "^  it(\.each)?\(" src/features/units/listSchema.test.ts) -eq 4 ]
---
Create one new file, `UI/src/features/units/listSchema.test.ts`. Start it exactly like this:

```ts
import { describe, expect, it } from 'vitest'
import { en } from '@/i18n/en'
import { es } from '@/i18n/es'
import { listErrorText, listSchema } from './listSchema'

describe('listSchema', () => {
```

Inside `describe`, write these four tests, in this order, and nothing else:

1. `it('removes the spaces around the list', ...)`: `listSchema.parse({ text: '  My list \n' }).text` is `'My list'`.
2. `it('accepts 20,000 characters', ...)`: `listSchema.safeParse({ text: 'x'.repeat(20_000) }).success` is `true`.
3. `it('asks for a list when there are only spaces', ...)`: take `error` from `listSchema.safeParse({ text: '   ' })`. `listErrorText(error?.issues ?? [], en.list)` is `en.list.missing`, and `listErrorText(error?.issues ?? [], es.list)` is `es.list.missing`.
4. `it('refuses more than 20,000 characters', ...)`: the same with `{ text: 'x'.repeat(20_001) }` and `tooLong` in place of `missing`.
