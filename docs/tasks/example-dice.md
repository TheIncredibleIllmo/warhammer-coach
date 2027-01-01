---
role: implementer
level: 1
edit: UI/src/components/ExampleDice.tsx
read: UI/src/components/ExampleDice.stories.tsx, UI/src/components/DieFace.tsx
verify: cd UI && npx biome check src/components/ExampleDice.tsx && npx tsc --noEmit 2>&1 | grep "components/ExampleDice" ; test -f src/components/ExampleDice.tsx && npx vitest run --project storybook src/components/ExampleDice.stories.tsx
---
Create the new file `UI/src/components/ExampleDice.tsx`. The stories file shows how it is used and what it must do.

1. `import { DieFace } from './DieFace'`
2. `export type ExampleDie = { value: number; works: boolean; note: string }`
3. `type Props = { dice: ExampleDie[] }`
4. `export function ExampleDice({ dice }: Props)` returns a `<ul className="flex flex-wrap gap-4">`.
5. One `<li>` for each die, with `aria-label` made of value, colon, space and note, such as `6: 2 hits`. Classes: `flex w-16 flex-col items-center gap-1 text-center text-sm`.
6. In it, first a `<span>` around `<DieFace value={die.value} className="size-10" />`. Its classes are `rounded-lg border-2 p-0.5`, then `border-hit` when the die works, otherwise `border-dashed border-miss`.
7. Then a `<span>` with the mark `✓` or `✕`, one space and the note, in the class `text-hit` or `text-miss`.

The key of each `<li>` is `` `${index}-${die.value}` ``; build a list with ids before the return, because Biome refuses an index used directly as key. Single quotes, no semicolons, two spaces.
