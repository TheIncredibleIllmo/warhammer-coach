---
name: ui-feature
description: "Add or change a page or feature in the React app: route, server data, client state and mocks. Use for anything in UI/src/features or UI/src/routes."
---

# UI feature

Patterns in `UI/src/features/`: `stratagems/` for a page that shows data, `lessons/` for steps, `training/` for a running drill.

## Where state lives
| State | Tool | Example |
| :--- | :--- | :--- |
| Data owned by the API | TanStack Query, `src/api/queries.ts` | progress, player |
| A running multi-step game | Redux Toolkit slice in the feature | `drillSlice.ts` |
| A choice that belongs to this device | Zustand, `src/app/preferences.ts` | skip ahead, language |
| In the URL | TanStack Router search, checked with Zod | `?skill=wound` |
| One component | `useState` | an open menu |

Never copy the same data into two of these.

## Steps
1. API changed? Build it, then run `npm run api:types`. Never edit `schema.d.ts` or `routeTree.gen.ts`: `npm run check` updates the routes.
2. Add the call to `src/api/client.ts` (Axios) and a query to `queries.ts`.
3. Add the MSW handler to `src/mocks/handlers.ts` and its data to `data.ts`, typed with the API types.
4. Build presentational parts with `ui-component`.
5. Texts in `src/i18n`, both languages.
6. Page: handle loading, error with retry, and empty.
7. Route file in `src/routes/` only connects the URL to the page.
8. Test with `ui-tests`.

Work without the back end: `npm run dev:mock`.
