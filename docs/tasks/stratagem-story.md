---
role: tester
level: 1
edit: UI/src/features/stratagems/StratagemItem.stories.tsx
read: UI/src/components/TableSketch.stories.tsx
verify: cd UI && npm run -s check && npx vitest run --project storybook src/features/stratagems && [ $(grep -c "meta.story(" src/features/stratagems/StratagemItem.stories.tsx) -eq 3 ]
---
Create `UI/src/features/stratagems/StratagemItem.stories.tsx`. Write exactly this file:

```tsx
import { usePreferences } from '@/app/preferences'
import { stratagems } from '@/mocks/lessons'
import preview from '../../../.storybook/preview'
import { StratagemItem } from './StratagemItem'

const meta = preview.meta({
  component: StratagemItem,
  decorators: [
    (Story) => (
      <ul>
        <Story />
      </ul>
    ),
  ],
})
```

Then add three stories below it, each with `export const <Name> = meta.story({ ... })`:

1. `EveryUnit`: `args` is `{ advice: { ...stratagems[0], usable: true, units: [] } }`.
2. `NoUnit`: `args` is `{ advice: { ...stratagems[0], usable: false, units: [] } }`.
3. `SomeUnitsSpanish`: `args` is `{ advice: { ...stratagems[0], usable: true, units: ['Line Squad', 'Iron Walker'] } }`, and `beforeEach` sets the language like `ChargeSpanish` in the file you read.
