---
role: tester
level: 1
edit: e2e/tests/abilities.spec.ts
read: e2e/tests/plan.spec.ts, e2e/tests/words.ts
verify: cd e2e && npm run -s check && npx playwright test --list abilities | grep -q "Iron Walker"
---
Create one new file, `e2e/tests/abilities.spec.ts`. Copy the imports and the way of choosing English or Spanish from `plan.spec.ts`. It holds exactly one test, named `Iron Walker explains its abilities with an example`:

1. Go to `/units/iron-walker`.
2. Find the section: `const section = page.locator('section').filter({ has: page.getByRole('heading', { name: TITLE }) })`. TITLE is `What its abilities do` in English and `Qué hacen sus habilidades` in Spanish.
3. Expect the section to contain the headings (level 3) `Deadly Demise 1`, `TWIN-LINKED` and `SUSTAINED HITS 1`: use `section.getByRole('heading', { name: '...', exact: true })` and `toBeVisible()`.
4. Expect the section to contain the text `Twin Cannon`: `await expect(section).toContainText('Twin Cannon')`.

Nothing else. Single quotes, no semicolons, two spaces.
