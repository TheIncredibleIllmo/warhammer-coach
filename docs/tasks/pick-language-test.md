---
role: tester
level: 1
edit: UI/src/app/preferences.test.ts
read: UI/src/app/preferences.ts
verify: cd UI && npm run -s check && npx vitest run --project unit src/app/preferences.test.ts && [ $(grep -cE "^  it\(" src/app/preferences.test.ts) -eq 4 ]
---
Create one new file, `UI/src/app/preferences.test.ts`. It tests only the function `pickLanguage`. Start it exactly like this:

```ts
import { describe, expect, it } from 'vitest'
import { pickLanguage } from './preferences'

describe('pickLanguage', () => {
  it('takes Spanish from any country', () => {
    expect(pickLanguage(['es-MX'])).toBe('es-419')
  })
```

Add three more tests in the same form, then close the `describe` with `})`:

1. `takes English from any country`: the list `['en-GB']` gives `'en-US'`.
2. `skips a language the app does not speak`: the list `['fr-FR', 'es-ES', 'en-US']` gives `'es-419'`.
3. `falls back to English`: the list `['fr-FR']` gives `'en-US'`, and an empty list `[]` gives `'en-US'`. Two `expect` lines.

Single quotes, no semicolons.
