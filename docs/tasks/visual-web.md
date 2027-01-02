---
role: implementer
level: 2
edit: extractor/visual/web/package.json, extractor/visual/web/package-lock.json, extractor/visual/web/index.html, extractor/visual/web/vite.config.ts, extractor/visual/web/tsconfig.json, extractor/visual/web/src/main.tsx, extractor/visual/web/src/App.tsx, extractor/visual/web/src/api.ts, extractor/visual/web/src/ActionForm.tsx
read: extractor/visual/API.md
verify: cd extractor/visual/web && npm install && npx tsc --noEmit && npm run build
---
Build the screen described in `extractor/visual/API.md`, section Screen, with the API in section Actions. Use React 19, TypeScript, Vite and MUI 5 as the contract says. The app only calls `/api/actions` and `/api/run`: the server is built in parallel by another agent, so do not wait for it and do not write it.

`App.tsx` shows the five actions as a list of large buttons. `ActionForm.tsx` draws the fields of the selected action: a `file` or `folder` field is a text field with its help line, a `choice` field a select, a `flag` a checkbox. `api.ts` holds the two calls with their types. `main.tsx` mounts the app with a calm dark theme. Keep the components few and simple: at most three props each, and no state library.

Use `npm install` with `@mui/material@^5`, `@mui/icons-material@^5`, `@emotion/react`, `@emotion/styled`. Add the dev proxy for `/api` to `127.0.0.1:8765` in `vite.config.ts`.

English only, plain words. Do not use colour alone to show a status. Do not add any other file.
