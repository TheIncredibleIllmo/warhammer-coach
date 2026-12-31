# Local coding model evaluation, 2026-12-31

Comparison of local Ollama models on a 12 GB NVIDIA GeForce RTX 3060 (Windows PC, Ollama `0.40.26` with `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_CONTEXT_LENGTH=32768`) to decide whether `mimo-v2.6:9b-q4_K_M` is fit for local orchestration/OpenCode or should be replaced by Gemma or Qwen.

**Short answer:** Replaced `mimo-v2.6:9b-q4_K_M` with **`qwen3.5:9b`** as the OpenCode default on the Windows PC, kept **`gemma4:12b`** for scoped `tools/run_task.py` / Cline tasks (with an explicit output budget), and configured OpenCode's `limit.context` (`32768`) to match Ollama.

---

## Why MiMo truncated in OpenCode

Inspecting OpenCode's logs and session messages for `"Display the current agentic orchestration diagram for this project."` showed two separate causes:

1. **Context-limit mismatch (`262144` reported vs `32768` actual):** OpenCode reads the model's theoretical max context (`262144`) from `/api/show`, while Ollama runs with `OLLAMA_CONTEXT_LENGTH=32768`. Because OpenCode never compacted before 32K, every `finish="length"` error occurred at `input + cache + output = 32768` (leaving 1–960 tokens for output). OpenCode treated `finish="length"` as an output limit (`continueOutputLimit`), injected continuation prompts, and aborted after two retries. This affects **any** Ollama model in OpenCode unless `limit.context` is set explicitly.
2. **Model loops and context bloat:** Early in the session, MiMo ran a recursive directory listing (~14K tokens) and got stuck in regex debugging and repetitive `<thinking>` loops (`presence_penalty: 0` in Ollama).

---

## Benchmark results (Ollama `0.40.26`, 32K context)

Suite run against local Ollama (`16K` and `32K` VRAM placement, 13 tool calls across `read_file`, quoted regex `edit_file`, and mixed-quote `write_file`, workflow diagram generation from `CLAUDE.md` + `docs/orchestration.md` + `docs/token-control.md`, the frozen `edge-test` canary against all 4 planted bugs in `docs/canaries/fixtures.py`, and a 24K-token prompt stress test):

| Model | Disk / VRAM @ 32K | Speed @ 32K | Tool calls (`read` / `edit` / `quote_write`) | Diagram task (`7K` prompt) | `edge-test` canary (`4` bugs) | 24K stress diagram (`num_predict=8192`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`mimo-v2.6:9b-q4_K_M`** *(removed)* | 6.6 GB / 6.2 GB (`100% GPU`) | 59.5 tok/s | `1/3` (2x `{}`), `5/5`, `4/5` (1x `length`) | Pass (`51.5s`, `6/7` kw) | **Fail** (`SyntaxError`, `0/4` bugs) | Pass (`71.3s`, `6/7` kw) |
| **`qwen3.5:9b`** | 6.6 GB / 6.2 GB (`100% GPU`) | 54.4 tok/s | **`3/3`, `5/5`, `5/5` (13/13)** | Pass (`82.9s`, `6/7` kw) | **Pass (`28.6s`, `4/4` bugs)** | **Pass (`99.2s`, `7/7` kw)** |
| **`gemma4:12b`** (`num_predict=4096`) | 8.0 GB / 10.2 GB* (`100% GPU`) | 55.6 tok/s | **`3/3`, `5/5`, `5/5` (13/13)** | **Fail** (`length` @ 4096 thinking, `0` content) | **Fail** (`length` @ 4096 thinking) | — |
| **`gemma4:12b`** (`num_predict=12288`, `think=True`) | 8.0 GB / 10.2 GB* (`100% GPU`) | 62.2 tok/s | *(same 13/13)* | Pass (`72.4s`, `6/7` kw) | **Pass (`28.3s`, `4/4` bugs)** | Pass (`71.4s`, `7/7` kw, `num_predict=8192`) |
| **`gemma4:12b`** (`num_predict=12288`, `think=False`) | 8.0 GB / 10.2 GB* (`100% GPU`) | 57.8 tok/s | *(same 13/13)* | Pass (`16.0s`, `6/7` kw) | **Pass (`9.2s`, `4/4` bugs)** | — |
| **`qwen3:8b`** *(removed)* | 5.2 GB / 7.7 GB (`100% GPU`) | 57.0 tok/s | `3/3`, **`0/5`**, `3/5` | Pass (`25.9s`, `6/7` kw) | **Fail** (`SyntaxError`, `0/4` bugs) | — |

*\*`ollama ps` reported `1.0 GB` for `gemma4:12b` at 32K, while `nvidia-smi` measured `10,247 MiB / 12,288 MiB` used.*

---

## Orchestration decisions

- **Drop `mimo-v2.6:9b-q4_K_M` and do not adopt `qwen3:8b`.** MiMo dropped required arguments (`{}`) on `2/3` simple `read_file` calls and produced a `SyntaxError` on `edge-test`. `qwen3:8b` failed `5/5` quoted `edit_file` calls and also produced a `SyntaxError` on `edge-test`.
- **Use `qwen3.5:9b` as the primary 12 GB-card OpenCode / interactive local model.**
  - `13/13` across all tool-call checks, `4/4` planted bugs caught on `edge-test` out of the box, and `7/7` keywords at 24K prompt context.
  - Uses `6.2 GB` VRAM at 32K (wide safety margin on a 12 GB GPU) and sets `presence_penalty: 1.5` in Ollama, avoiding MiMo's repetition loops.
- **Keep `gemma4:12b` for scoped Level 1 tasks (`docs/gemma-report.md`).**
  - Matches `13/13` tool calls and `4/4` on `edge-test` once `num_predict` is high enough (`>= 8192`–`12288`) or `think=False`, but consumes `10.2 GB` of `12 GB` VRAM at 32K and burns >11K chars in `<thinking>` by default, causing 4K-capped outputs to truncate with empty content.
- **Fix OpenCode's Ollama context limit (applied).** In `~/.config/opencode/opencode.json` (and `tools/setup-local-coding.ps1`, see [windows-pc.md](windows-pc.md)), `"model"` is set to `"ollama/qwen3.5:9b"` and `providers.ollama.models` explicitly sets `limit.context: 32768` (`output: 8192` for `qwen3.5:9b`, `12288` for `gemma4:12b`) so OpenCode compacts before hitting Ollama's 32K wall. Verified end-to-end with `opencode run --standalone --auto --format json` reading `docs/orchestration.md`: called `read` cleanly (`10,561` input, `77` output) and returned a fenced Mermaid diagram with `reason: "stop"` (`16,546` total tokens, `459` output tokens, no truncation).
- **Ollama vs. standalone `llama.cpp` (`llama-server`):** Not worth switching for `qwen3.5:9b` or `gemma4:12b`. Ollama `0.40.26` already runs both `100% GPU` using its `llamacpp` runner backend at 54–62 tok/s, and neither finalist suffers from MiMo's empty-`{}` tool-parser bug (`13/13` in Ollama). Revisit `llama-server` only if testing 30B+ MoE models (`--n-cpu-moe`), pushing `gemma4:12b` past 32K with `q4_0` KV cache, or hitting a harness-specific parser bug.
