---
role: tester
level: 1
tool: gemma
edit: UI/src/features/units/PrintedDetails.stories.tsx
read: UI/src/features/units/PrintedDetails.tsx, UI/src/features/units/PrintedStratagem.stories.tsx
verify: cd UI && test -f src/features/units/PrintedDetails.stories.tsx && npx biome check src/features/units/PrintedDetails.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/units/PrintedDetails.stories.tsx
---
Write one new file, `PrintedDetails.stories.tsx`, in the same form as `PrintedStratagem.stories.tsx`.

Start it with these lines:

```
import { expect } from 'storybook/test'
import { yours } from '@/mocks/codex'
import preview from '../../../.storybook/preview'
import { PrintedDetails } from './PrintedDetails'

const meta = preview.meta({ component: PrintedDetails })

if (!yours.stratagems[0]) {
  throw new Error('A stratagem fixture is required.')
}
```

Then one story `AllParts` with `args: { stratagem: yours.stratagems[0] }`, and one test for it: the texts `One friendly WALKER unit.` and `That unit polishes its lamps.` are in the document.

Change no other file.
