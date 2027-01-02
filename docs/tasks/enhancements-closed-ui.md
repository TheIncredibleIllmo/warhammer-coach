---
role: implementer
level: 1
tool: gemma
edit: UI/src/features/units/DetachmentCard.tsx
read: UI/src/features/battlefield/BattlefieldPage.tsx
verify: cd UI && grep -q "<details" src/features/units/DetachmentCard.tsx && test "$(grep -c '<details' src/features/units/DetachmentCard.tsx)" = 2 && npx biome check src/features/units/DetachmentCard.tsx && npx tsc --noEmit
---
The list of enhancements starts closed. One edit in one place, in `DetachmentCard.tsx`.

Replace this:

```tsx
        <div className="flex flex-col gap-3">
          <h3 className="text-sm font-semibold text-soft">{texts.enhancements}</h3>
          <ul className="flex flex-col gap-3">
            {detachment.enhancements.map((enhancement) => (
```

with this:

```tsx
        <details>
          <summary className="cursor-pointer">
            <h3 className="inline text-sm font-semibold text-soft">{texts.enhancements}</h3>
          </summary>
          <ul className="mt-3 flex flex-col gap-3">
            {detachment.enhancements.map((enhancement) => (
```

and close that block with `</details>` in place of its `</div>`. Change nothing else.
