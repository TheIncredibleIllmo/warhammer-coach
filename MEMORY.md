# Lessons learned

For every agent. One line for each lesson: what happened, then what to do. It is public: no names, no private data, no game text.
Claude Code adds a line when a collision, a wrong check or weak work cost a try. A lesson that a tool now enforces is deleted. At most 30 lines.

## Collisions
- A script changed files without a claim, and the runner put the old version back. Claim first: `tools/claims.py take <file>`.
- While an agent changes `tools/run_task.py`, no other task can start in that folder. Change it in a copy: `tools/workspace.py add`.
- A command that switches or merges a branch is refused while an agent works in any repo it might touch. Run it alone, with `git -C <repo>`.
- The local `main` was up to 20 commits old. Start a branch with `git switch --no-track -c <owner>/<topic> origin/main`, after a fetch.
- A pipeline and the local app need the same ports. Before `tools/stack.sh e2e`, look whether a pipeline runs.
- The UI commit check compares its types with the API folder as it is checked out. Put both folders on matching branches first.

## Writing a task
- 14 of 92 runs failed because the check was wrong, not the agent. The runner shows why the check fails on untouched code: read that line. Every limit in the check, such as a number of lines, also stands in the task text.
- Every file that the check needs changed belongs in `edit:`.
- Name exact words of the app only after looking them up in the code.
- Ollama cannot parse some of Gemma's edits when the new text is full of mixed quotes: six edits lost in two tasks. No such task for Gemma, and give it the first lines ready to copy.

- A test file that the agent may not edit lacked a `using`, so right work failed twice. Build the test project once, with a stub, before you hand out.
- The commit check refuses failing tests, so a contract cannot be committed for `--copies`. Run such tasks in the project folder, one lane per repo.

- A test sheet of mine was in the wrong format. The agent bent the product code to fit it, and everything was green. In a review, ask of each odd line: which real input needs this?
- The runner undoes changes outside its task. Generate files such as `schema.d.ts` after the run in that repo, not during it.
- A contract test of mine broke the lint, so right work failed twice. Lint your own tests before you hand out.
- Three distances checked by hand matched the code, and both measured from the wrong point. Check a number against the rule that says how to measure it.
- Every check was green and the owner still found texts that nobody could understand. No check reads like a beginner: `docs/wording.md` is the specification, and a review reads each text aloud, in both languages.
- Told to avoid one phrase, an agent wrote a stiffer one ("meets the listed requirement (5+)") and changed the test to match. Look at each changed test line first: it shows where the text got worse.
- A new commit check refused its own author, because the file still held an old problem. I then cleaned that file by hand, and the task for it could not start: its check had nothing left to find. Run each `verify` again after you touch a task's files.
- I put a rule that only fan sites confirm into an app text, and the review stopped it. What the library marks as unverified stays out of `en.ts` and `es.ts`: name the word and point to the cards.
- A search for texts that tests pin missed sentences with a name filled in. Run the integration tests too before you call a rewording done.

## Reporting
- "The app runs" was said of an app that was stopped. Ask it first, then say it.
- Something was offered as new that the app already had. Look in the code before you propose.
- A check piped into `tail` hid its failure, the commit was refused, and a finding was answered and resolved anyway. Auto-merge took the old code. Answer only after the fix shows on the pushed branch.

## Writing tests
- Dice are random. A test that needs a certain result sets the seed, or repeats until it has one. The runner runs new tests five times; name the fast command in `repeat:`.
- A page test with a dropdown finds it by role: its label also contains the options.
- Look at how the page really gets there. Two questions come before the attack of a shooting lesson.
- The rules text ends some headings with a control character, and invented test data did not. A parser of it needs a test with one.

## Tools
- Two sources may give different places for the same thing: the deployment card and the table map put the home objective 4 inches apart. Measure the one the player sees.
- Two Azure subscriptions of the owner share one name. Name them by id, never by name.
- A storage decision made in chat was lost. Write a decision into `docs/` the same day.
- A local model can loop inside one answer for ten minutes, and tokens are only reported when the answer ends. The runner stops it after 5,000 pieces.
- Cline drops a settings file it finds invalid and quietly asks the Ollama of this computer. "model not found" for Qwen means that: `updatedAt` must end in `Z`.
- On a Mac `tailscale file cp` cannot read files itself: hand it the bytes on stdin with `--name`.
- A canary failed twice because Docker was off, not because of the agent. Before a canary or an integration test: `docker info`.
- "0 tokens" means that the agent never worked: look at its quota before you try again. Nobody buys more.
- GitHub may refuse GraphQL while REST still answers. Ask rarely, and never in a loop.
- Codex runs a command whose hook answers "ask": for Codex a guard must refuse. Its project hooks run only when trusted.
- git add of a folder also takes editor swap files. Read the list of staged files before a commit.
- A copy of the project is not a sandbox: a model wrote into the real one by absolute path. The guard now refuses it for file tools, not for shell commands.
- Cline ends the whole session when a hook refuses a call, and does not show the model why.
- A local embedding model put the right rule section in its top three for 6 of 20 explanations at best. Do not retry that without a new method.
