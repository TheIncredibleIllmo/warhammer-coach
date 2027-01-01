---
role: tester
level: 1
edit: UI/src/features/battlefield/ScoreList.stories.tsx
read: UI/src/features/battlefield/ScoreList.tsx, UI/src/features/units/PrintedStratagem.stories.tsx
verify: cd UI && test -f src/features/battlefield/ScoreList.stories.tsx && npx biome check src/features/battlefield/ScoreList.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/features/battlefield/ScoreList.stories.tsx
---
Write one new file, `ScoreList.stories.tsx`, in the same form as `PrintedStratagem.stories.tsx`.

Start it with these lines:

```
import { expect } from 'storybook/test'
import preview from '../../../.storybook/preview'
import { ScoreList } from './ScoreList'

const meta = preview.meta({ component: ScoreList })

const harbor = { when: 'End of your turn', what: 'You hold the lighthouse.', points: '3' }
const boats = { when: 'End of the battle', what: 'Each boat that is still there.', points: '2 for each' }
```

Then one story `TwoWays` with `args: { scoring: [harbor, boats] }`, and one test for it: the texts `You hold the lighthouse.` and `Each boat that is still there.` are in the document, and `canvas.getAllByRole('listitem')` has length 2.

Change no other file.
