---
role: documenter
level: 2
edit: docs/frontend-design.md, docs/product.md
read: docs/decisions/play-turn.md, docs/wording.md
verify: grep -q "at most 13" docs/product.md && grep -q "atMost" docs/frontend-design.md && grep -q "404" docs/frontend-design.md && grep -q "Missing" docs/frontend-design.md && test $(git diff --numstat -- docs/product.md docs/frontend-design.md | awk '{a+=$1} END {print a}') -le 14
---
Two things in the app are new and the docs do not know them. Add them in the style of the lines around them: short sentences, no new headings, at most 14 added lines in both files together. Do not rewrite what is there.

1. The step counter of a lesson.
   - Most lessons show "Step 3 of 9". In "Play one turn" the dice decide how many steps there are, so the real number would tell the player that the charge fails. The API sends `atMost` in the lesson and in `halfway` of the lesson list, and it is null for every other lesson.
   - With `atMost`, every step but the last shows "Step 3 of at most 13", also on the home page, and the progress bar counts up to it. The last step shows the real number and a full bar.
   - `docs/product.md`, in the paragraph about "Play one turn": one sentence for the player's side.
   - `docs/frontend-design.md`, section "A lesson step": how the app does it, with the names `atMost` and `LessonPlayer`.
2. An address that is not there.
   - A player who changed their list may open the page of a unit that is no longer in it. The API answers 404. `isMissing` in `src/api/client.ts` notices it, and the component `Missing` says what is not there, with a link back and no button to try again. Used by the pages of a unit, a lesson and an enemy army. Every other failure shows `Notice` with the button.
   - `docs/frontend-design.md`, section "Choices".
