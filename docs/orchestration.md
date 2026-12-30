# Who does what

| Agent | Give it | Keep away from |
| :--- | :--- | :--- |
| Claude Code | Specs, schema, migrations, hard queries, review | Boilerplate others can do |
| Antigravity | Scaffold, one complete slice from a written spec, integration tests | Changing the design |
| Cline + `gemma4:12b` | One file: a validator, a DTO, validator tests, README text | Multi-file work, queries, migrations, packages |

Run one agent at a time in a working tree. For parallel work give each its own `git worktree`.

## Loop
1. Claude writes a spec in `docs/specs/<use-case>.md`: route, request, response, rules, query shape, tests.
2. Antigravity implements it. Cline takes leftover single-file tasks.
3. Claude runs `review-slice`. The author fixes.
4. You approve the commit.

## Prompts
Skills are also the slash commands in all three tools, so there are no separate prompt files.

- **Spec (Claude):** `Write docs/specs/<name>.md for <feature>. No code.`
- **Build (Antigravity):** `/new-slice Implement docs/specs/<name>.md. Change nothing outside it.`
- **Small task (Cline):** `/write-tests Add tests for the validator in API/src/Api/Features/<Area>/<File>.cs. Edit only the test file.`
- **Review (Claude):** `/review-slice <name>`

## Hooks
All logic is in `.agents/hooks/agent_hook.py`.

| Check | Claude | Antigravity | Cline CLI | git |
| :--- | :-: | :-: | :-: | :-: |
| Block destructive commands and secrets | yes | yes | yes, not in yolo | no |
| Ask before commit or push | yes | yes | yes, not in yolo | no |
| Format edited C# | yes | yes | yes, not in yolo | no |
| Build and test before finishing | yes | yes | no | at commit |
| Refuse data files in a commit | no | no | no | yes |

Agent hooks are guard rails, not security: Antigravity ignores a hook that crashes, and Cline skips hooks in yolo mode, which is the default for `cline "prompt"`. Always use `--act` or `--plan`.

## Setup on a new machine
    git config core.hooksPath .githooks

## Cline with Ollama
Set the context length to 32K (`cline local`), then:

    cline --act --auto-approve false -P ollama -m gemma4:12b "<small task>"
