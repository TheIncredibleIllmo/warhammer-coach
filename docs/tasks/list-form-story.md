---
role: tester
level: 1
edit: UI/src/features/units/ListForm.stories.tsx
read: UI/src/features/player/PlayerForm.stories.tsx
verify: cd UI && npm run -s check && npx vitest run --project storybook src/features/units && [ $(grep -c "meta.story(" src/features/units/ListForm.stories.tsx) -eq 3 ] && [ $(grep -c "Empty.test(" src/features/units/ListForm.stories.tsx) -eq 2 ]
---
Create one new file, `UI/src/features/units/ListForm.stories.tsx`. Start it exactly like this:

```tsx
import { expect, fn } from 'storybook/test'
import { usePreferences } from '@/app/preferences'
import preview from '../../../.storybook/preview'
import { ListForm } from './ListForm'

const meta = preview.meta({ component: ListForm, args: { onSave: fn(async () => true) } })

export const Empty = meta.story({})

export const Refused = meta.story({ args: { serverError: 'We found no units in this text.' } })

export const EmptySpanish = meta.story({
  beforeEach: () => {
    usePreferences.setState({ language: 'es-419' })
  },
})
```

Below it, add two tests. Write them like the tests in the file you read, with `Empty.test('...', async ({ canvas, userEvent, args }) => { ... })`:

1. `'asks for a list and does not save'`: click the button named `Use this list`. Then `await canvas.findByText('Paste your army list first.')` is visible, and `args.onSave` was not called.
2. `'saves the pasted text'`: type `My list` into the field with the label `Army list text`, click the button named `Use this list`. Then `args.onSave` was called with `'My list'`.
