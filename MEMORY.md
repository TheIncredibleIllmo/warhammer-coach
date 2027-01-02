# Lessons learned

For every agent. One line for each lesson: what happened, then what to do. It is public: no names, no private data, no game text.
Claude Code adds a line when a collision, a wrong check or weak work cost a try. A lesson that a tool now enforces is deleted. At most 30 lines.

## Collisions
- A script changed files without a claim, and the runner put the old version back. Claim first: `tools/claims.py take <file>`.
- A pipeline and the local app need the same ports. Before `tools/stack.sh e2e`, look whether a pipeline runs.
- The UI commit check compares its types with the API folder as it is checked out. Put both folders on matching branches first.
- Two commits at the same moment made a `tools` test fail: it compares the temp folder before and after. Commit one repo after the other.
- Vite refuses a second dev or preview server in the same folder. To look at a change beside the owner's running app: a build in a temp folder, served with an API and a throwaway database on other ports.

## Writing a task
- 14 of 92 runs failed because the check was wrong, not the agent. The runner shows why the check fails on untouched code: read that line. Every limit in the check, such as a number of lines, also stands in the task text.
- Contract tests of mine lacked a `using` or broke the lint, and right work failed four times. Build and lint them with a stub before you hand out.
- Name exact words of the app only after looking them up in the code.
- Ollama cannot parse some of Gemma's edits when the new text is full of mixed quotes: six edits lost in two tasks. No such task for Gemma, and give it the first lines ready to copy.
- The commit check refuses failing tests, so a contract cannot be committed for `--copies`. Run such tasks in the project folder, one lane per repo.
- A test sheet of mine was in the wrong format. The agent bent the product code to fit it, and everything was green. In a review, ask of each odd line: which real input needs this?
- The runner undoes changes outside its task. Generate files such as `schema.d.ts` after the run in that repo, not during it.
- Three distances checked by hand matched the code, and both measured from the wrong point. Check a number against the rule that says how to measure it.
- Every check was green and the owner still found texts that nobody could understand. No check reads like a beginner: `docs/wording.md` is the specification, and a review reads each text aloud, in both languages. Look at changed test lines first: they show where a text got worse.
- I put a rule that only fan sites confirm into an app text, and the review stopped it. What the library marks as unverified stays out of `en.ts` and `es.ts`: name the word and point to the cards.
- A search for texts that tests pin missed sentences with a name filled in. Run the integration tests too before you call a rewording done.
- An average hid that one weapon fires once in the whole battle and another hurts its own unit. For every number the app advises with, ask what it leaves out, and say it.

## Reporting
- A check piped into `tail` hid its failure, the commit was refused, and a finding was answered and resolved anyway. Auto-merge took the old code. Answer only after the fix shows on the pushed branch.
- The pull request review skips documents that come with code, and failed three times on 24 files. Of 30 files it skipped 16: stories, mocks, texts. Documents get their own pull request, and each one stays under 15 files: cut it in stacked parts before the first push. To hold one back, turn auto-merge off after every push, because a workflow turns it on again.
- I called a review finding real after reading it, and it was not: a test on the real input showed that no list can reach that line. Run the finding before you repeat it.
- A finished screen hid what every test had passed: "takes 6 of its 6 wounds" read as if the player's own unit was hurt. Look at the real screen before you call a text done.

## Writing tests
- Dice are random. A test that needs a certain result sets the seed, or repeats until it has one. The runner runs new tests five times; name the fast command in `repeat:`.

## Tools
- Two Azure subscriptions of the owner share one name. Name them by id, never by name.
- Cline drops a settings file it finds invalid and quietly asks the Ollama of this computer. "model not found" for Qwen means that: `updatedAt` must end in `Z`.
- On a Mac `tailscale file cp` cannot read files itself: hand it the bytes on stdin with `--name`.
- A canary failed twice because Docker was off, not because of the agent. Before a canary or an integration test: `docker info`.
- "0 tokens" means that the agent never worked: look at its quota before you try again. Nobody buys more.
- GitHub may refuse GraphQL while REST still answers. Ask rarely, and never in a loop.
- Codex runs a command whose hook answers "ask": for Codex a guard must refuse. Its project hooks run only when trusted.
- git add of a folder also takes editor swap files. Read the list of staged files before a commit.
- A copy of the project is not a sandbox: a model wrote into the real one by absolute path. The guard now refuses it for file tools, not for shell commands.
- Gemma repeats line breaks without end when it copies a page with white space. Ask for one single line. All tests were green: only a real photo showed it.
- To play-test without touching the owner's progress: `COACH_EPHEMERAL=true Library__Account=<account> tools/stack.sh up` starts an empty database with the real army.
- Two API types with the same short name become one in the OpenAPI file, and nobody complains: `GetUnit.Choice` took the shape of the lesson's `Choice`. After a contract change, search the generated file for the new name.
- The commit guard checks every repo with changes. While a UI task is half done, an API commit is refused: wait for it, never go around it.
