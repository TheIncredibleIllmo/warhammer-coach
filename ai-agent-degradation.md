# AI Agent Degradation & Multi-Agent Workflow Playbook

A practical reference for detecting performance drift and hallucinations in AI coding agents, paired with guardrails, context-management habits, and evaluation setups for a multi-agent workflow (**Claude Code CLI**, **Antigravity**, **Codex CLI**, and **Cline + Ollama / Gemma 4:12b**).

---

## Part 1: Detecting Agent Degradation & Hallucinations

Because AI agents operate in multi-step loops, small drops in reasoning accuracy compound quickly across tool calls and file edits.

### 1. Observable Behavioral Symptoms
In day-to-day usage, a degrading agent typically shows distinct warning signs before total failure:

* **Instruction Drift & Amnesia:** Ignoring explicit constraints in system prompts (such as `AGENTS.md` or `CLAUDE.md` rules) as the context window fills up, or reverting to outdated patterns mid-session.
* **Hallucinated Tool Calls & Parameters:** Inventing non-existent CLI flags, file paths, API endpoints, or package versions instead of verifying them via file reads or documentation lookups.
* **Infinite Fix Loops:** Repeating the exact same failed terminal command or code edit three or more times without changing its hypothesis.
* **Premature Completion / Laziness:** Summarizing remaining steps with placeholders (`// TODO: implement rest`) or claiming a build passed without actually running the verification command.

### 2. Quantitative Metrics to Track
Move beyond subjective checks by measuring agent reliability over time:

* **Pass@1 vs. Pass@k Rate:** How often the agent solves a standardized task on the first attempt versus needing multiple retries or human interventions.
* **Tool Call Error Rate:** The percentage of tool executions (bash commands, file edits, MCP calls) that return syntax errors, exit codes `> 0`, or invalid arguments.
* **Tokens-per-Successful-Task:** A sudden spike in token consumption or turn count for routine tasks indicates the agent is wandering, re-reading files unnecessarily, or stuck in reasoning loops.
* **Regression Rate:** How frequently fixing one issue breaks previously working functionality or tests.

### 3. Systematic Evaluation Methods
* **Golden Dataset / Eval Suite:** Maintain 10–20 representative tasks from your actual codebase (e.g., adding a new API endpoint, fixing a specific bug, writing a migration) with automated test assertions. Run the agent against these after model updates or prompt changes.
* **LLM-as-a-Judge & Deterministic Checks:** Pair deterministic checks (compilers, linters, unit tests) with an automated grader that inspects the agent's execution trace to flag ungrounded claims or skipped instructions.
* **Trajectory Auditing:** Inspect raw execution logs—not just the final output—to verify whether the agent followed sound reasoning steps rather than arriving at an answer by luck.

### 4. Common Root Causes of Sudden Drops
When an agent's output quality drops abruptly, it usually stems from one of four causes:

1. **Context Window Saturation ("Context Rot"):** Reasoning quality degrades sharply once active context passes 40–60% of the model's limit, even if the model technically supports larger windows.
2. **Silent Provider Updates or Quantization:** Cloud providers occasionally adjust routing, safety filters, or serving optimizations, while local quantized models (e.g., 4-bit GGUF) lose multi-step planning precision compared to full-precision weights.
3. **Tool / MCP Bloat:** Connecting too many MCP servers floods the system prompt with dozens of tool schemas, confusing tool selection and increasing hallucinations.
4. **Over-Permissive Autonomy:** Running in full auto-approve mode without checkpoints allows minor early hallucinations to snowball across dozens of files before intervention.

---

## Part 2: Guardrails, Context Habits & Evaluation Setup

When using **Claude Code CLI** as an orchestrator delegating to **Antigravity**, **Codex**, and **Gemma 4:12b via Cline and Ollama**, degradation most often stems from **cross-agent state drift** and **local model context overload**.

### 1. Cross-Agent Guardrails (Preventing Drift & Hallucinations)
* **Enforce a Single Source of Truth (`AGENTS.md`):**
  * Keep all non-negotiable rules (architecture, stack conventions, forbidden patterns, build/test commands) in a concise root `AGENTS.md`.
  * Reference it via `@AGENTS.md` in `CLAUDE.md` and `.clinerules` so Claude Code and Cline read the exact same constraints. Codex and Antigravity read `AGENTS.md` by themselves; Codex only from the folder it starts in up to the root.
  * Keep `AGENTS.md` under **150 lines**—bloated rule files cause smaller models like Gemma 4:12b to drop instructions.
* **Strict Role Separation by Model Capability:**
  * **Claude Code (Orchestrator):** Architecture planning, cross-file refactoring, code review, and writing task specs.
  * **Antigravity / Codex (Builders):** A slice, a feature or a fix with a failing test, across several files, from a written task.
  * **Cline + Gemma 4:12b (Local Worker):** Scoped, single-file edits, boilerplate generation, unit test writing, and repetitive tasks where the spec is already clear. Avoid assigning multi-file architecture planning to a 12B local model.
* **Deterministic "Done" Gates (Hooks & Scripts):**
  * Never rely on an agent's verbal claim that a task succeeded.
  * Configure **Claude Code Hooks** (`PostToolUse` or `Stop` hooks) or a single `verify.sh` script that automatically runs your compiler, linter, and unit tests before any agent can mark a subtask complete.
* **Git Worktrees for Parallel Agents:**
  * When Claude Code orchestrates Antigravity or Cline concurrently, isolate each worker in its own `git worktree` (or feature branch).
  * Require Claude to review the `git diff` before merging changes back into your main working branch.

### Codex: what to watch
Seen on 2026-12-30, when it replaced Copilot:

| Symptom or risk | Cause | Guard |
| :--- | :--- | :--- |
| Edits a file another agent holds | In a folder that is not trusted, project hooks are skipped and the run goes on | `tools/run_task.py` passes the hooks on the command line. By hand: trust the folder, approve them with `/hooks` |
| Commits without asking | A hook that answers "ask" is ignored | For Codex the guard refuses |
| Connectors, sub-agents, web search in a task | The ChatGPT account and the CLI's own defaults | The runner switches them off. Check the tool list after a CLI update |
| Tries wasted, many tokens, nothing changed | The prompt told it to avoid the shell, which is how it reads files | Its prompt allows read-only commands |

### 2. Context-Management Habits (Stopping "Context Rot")
* **Hard Context Reset Between Subtasks:**
  * In Claude Code, run `/clear` (or `/compact` with a custom focus prompt) immediately after finishing a discrete feature or bug fix.
  * In Cline, start a **new task session** for every distinct file or ticket rather than chaining multiple requests in one thread.
* **Verify Ollama's Active Context Window (`num_ctx`):**
  * Ollama often defaults to a small context window (e.g., 2k–4k tokens) unless explicitly configured, silently truncating Cline's system prompt and file reads.
  * Create a custom `Modelfile` for Gemma 4 with an explicit context size suited to your VRAM (e.g., `PARAMETER num_ctx 16384` or `32768`), and monitor active memory/context usage with `ollama ps`.
* **Trim Cline's MCP Footprint:**
  * Every enabled MCP server injects tool definitions into every prompt.
  * For **Gemma 4:12b**, disable all non-essential MCP servers in Cline and keep only 1–2 active at a time (such as Context7 for live docs) to preserve reasoning capacity and prevent tool-schema hallucinations.
* **Spec-First Handoffs:**
  * Instead of passing raw conversation history from Claude to Cline, Antigravity or Codex, have Claude write a short markdown task brief (`TASK.md` containing target files, acceptance criteria, and exact test command).
  * Execute the worker on that brief alone, verify the output, and delete `TASK.md` once merged.

### 3. Lightweight Evaluation Setup (Detecting Degradation Early)
Built in this project: `tools/canaries.py run --tool <agent>` runs the five tasks in `docs/canaries/`, and `tools/usage.py drift` compares each agent with its past. The list below is the general recipe behind them.

* **Build a 5-Task "Canary" Benchmark Branch:**
  * Create a dedicated `eval/canary` branch in your repo with 5 frozen, representative micro-tasks:
    1. Add a validated API endpoint.
    2. Fix a failing query or database migration.
    3. Write a unit test covering an edge case.
    4. Refactor a component without breaking types.
    5. Debug a deliberately broken build.
* **Automated Pass/Fail Script:**
  * Pair each canary task with a shell assertion script (`git diff --stat` bounds + build + test suite).
  * Whenever you pull a new Ollama tag, change quantization, or update CLI tools, run the canary suite and track:
    1. **First-pass build/test success:** Did it pass without human intervention?
    2. **Diff hygiene:** Did it modify files outside the requested scope?
    3. **Turn/retry count:** Did Cline + Gemma get stuck in edit loops?
* **Session Log Auditing:**
  * Periodically inspect Cline's task history (`~/.cline/data/tasks/` or VS Code globalStorage) and Claude Code transcripts for **repeated failed commands** or **hallucinated file paths**—these are the earliest indicators that your `AGENTS.md` or MCP configuration needs pruning.
