---
role: tester
level: 1
edit: UI/src/components/RoleIcon.stories.tsx
read: UI/src/components/RoleIcon.tsx, UI/src/components/DieFace.stories.tsx
verify: cd UI && test -f src/components/RoleIcon.stories.tsx && npx biome check src/components/RoleIcon.stories.tsx && npx tsc --noEmit && npx vitest run --project storybook src/components/RoleIcon.stories.tsx
---
Write one new file, `UI/src/components/RoleIcon.stories.tsx`, in the same form as `DieFace.stories.tsx`.

Start it with exactly these lines:

```
import { expect } from 'storybook/test'
import preview from '../../.storybook/preview'
import { RoleIcon, roleShapes } from './RoleIcon'

const meta = preview.meta({ component: RoleIcon })
```

Then two stories:

1. `Lead` with `args: { role: 'Lead' }` and a `play` function: `canvasElement.querySelector('svg')` has the attribute `aria-hidden` with the value `true`. Use `await expect(...).toHaveAttribute('aria-hidden', 'true')`.
2. `AllRoles` with `args: { role: 'Lead' }` and `render: () => (<div className="flex gap-3"><RoleIcon role="Lead" /><RoleIcon role="Carry" /><RoleIcon role="Hunt" /><RoleIcon role="Hold" /><RoleIcon role="Fight" /><RoleIcon role="Shoot" /></div>)`, and a `play` function: `canvasElement.querySelectorAll('svg')` has the length `Object.keys(roleShapes).length`.

Change no other file.
