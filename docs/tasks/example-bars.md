---
role: implementer
level: 1
edit: UI/src/components/ExampleBars.tsx
read: UI/src/components/ExampleBars.stories.tsx, UI/src/components/ProgressBar.tsx
verify: cd UI && npx biome check src/components/ExampleBars.tsx && npx tsc --noEmit 2>&1 | grep "components/ExampleBars" ; test -f src/components/ExampleBars.tsx && npx vitest run --project storybook src/components/ExampleBars.stories.tsx
---
Create the new file `UI/src/components/ExampleBars.tsx`. The stories file shows how it is used and what it must do.

1. `export type ExampleBar = { label: string; value: number; best: boolean }`
2. `type Props = { bars: ExampleBar[] }`
3. `export function ExampleBars({ bars }: Props)`. First line: `const longest = Math.max(1, ...bars.map((bar) => bar.value))`
4. It returns a `<ul className="flex flex-col gap-2">` with one `<li key={bar.label} className="flex flex-col gap-1">` for each bar.
5. In it, first a `<div className="flex items-baseline justify-between gap-3">` with two spans: the label, and the value with `className="font-gauge text-lg font-semibold"`.
6. Then `<div aria-hidden="true" className="h-3 overflow-hidden rounded-full bg-line">`. Inside it one empty div with the attribute `data-length`, the style `width` as `(bar.value / longest) * 100` followed by a percent sign, and the classes `h-full rounded-full` plus `bg-accent` when `bar.best`, otherwise `bg-soft`.

Single quotes, no semicolons, two spaces.
