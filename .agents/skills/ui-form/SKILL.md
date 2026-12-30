---
name: ui-form
description: Build or change a form with TanStack Form and Zod. Use for any screen where the player types or selects values to save.
---

# UI form

Pattern: `UI/src/features/player/`.

1. Schema in `<name>Schema.ts` with Zod. Use the same limits as the API validator and say so in a comment. Its messages are names of texts, looked up by the form, so an open error follows the language.
2. Form component gets the current values and `onSave`. It does not call the API.
3. `useForm({ defaultValues, validators: { onSubmit: schema }, onSubmit })`.
4. Each control sits in `Field`, with `aria-invalid` and `aria-describedby="<id>-error"`.
5. Messages say how to fix it: "Train at least 5 cards."
6. The page owns the mutation, the saved message and the failure `Notice`.
7. Stories test one valid save and one invalid attempt that does not save.

No Formik: TanStack Form checks the Zod schema directly and infers its types from the values.
