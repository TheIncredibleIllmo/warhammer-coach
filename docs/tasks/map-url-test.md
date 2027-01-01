---
role: tester
level: 1
edit: UI/src/api/client.test.ts
read: UI/src/app/preferences.test.ts
verify: cd UI && test -f src/api/client.test.ts && npx biome check src/api/client.test.ts && npx tsc --noEmit && npx vitest run --project unit src/api/client.test.ts
---
Create one new file, `UI/src/api/client.test.ts`, with exactly this content:

```
import { describe, expect, it } from 'vitest'
import { mapUrl } from './client'

describe('mapUrl', () => {
  it('points at the picture of a table', () => {
    expect(mapUrl('harbor.svg')).toBe('/api/battlefield/maps/harbor.svg')
  })
  it('keeps a space or a slash inside the name', () => {
    expect(mapUrl('old harbor/east.svg')).toBe('/api/battlefield/maps/old%20harbor%2Feast.svg')
  })
})
```

Change no other file.
