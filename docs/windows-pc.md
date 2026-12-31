# The Windows PC

What is set up on the owner's Windows PC, checked on the machine on 2026-12-31. The Mac stays the main development machine. Addresses, names and access details are not written here: this repo is public.

## Hardware
Intel Core i7-10700K, 48 GB RAM, NVIDIA GeForce RTX 3060 12 GB, Windows 11 Pro.

## Installed
| Tool | Version |
| :--- | :--- |
| Ollama | 0.40.26, with `qwen3.5:9b` and `gemma4:12b` |
| OpenCode | 2.7.0 |
| Claude Code, Codex CLI, Antigravity CLI | 2.1.358, 0.180.0, 1.6.7 |
| .NET SDK | 10.0.405 |
| Node, npm | 24.22.3, 11.19.1 |
| Docker, Docker Desktop | 29.10.2, 4.103.0 |
| Git, GitHub CLI (signed in) | 2.56.1, 2.108.0 |
| Python | 3.14.11 |
| Tailscale, OpenSSH server | 1.106.6, running and automatic |

## Local model
`tools/setup-local-coding.ps1` installs Ollama and OpenCode, pulls `qwen3.5:9b`, sets the Ollama variables and checks GPU use and a tool call. It writes `opencode.json` only when there is none. `gemma4:12b` is pulled by hand: `ollama pull gemma4:12b`.

| Ollama variable (user) | Value |
| :--- | :--- |
| `OLLAMA_CONTEXT_LENGTH` | `32768` |
| `OLLAMA_FLASH_ATTENTION` | `1` |
| `OLLAMA_KV_CACHE_TYPE` | `q8_0` |
| `OLLAMA_NUM_PARALLEL`, `OLLAMA_MAX_LOADED_MODELS` | `1` |
| `OLLAMA_KEEP_ALIVE` | `-1` |
| `OLLAMA_HOST` | `0.0.0.0`; the firewall admits port 11434 from Tailscale addresses only, because Ollama has no login |

- OpenCode (`~/.config/opencode/opencode.json`): default model `ollama/qwen3.5:9b`, context limit 32768 for both models, output limit 8192 for `qwen3.5:9b` and 12288 for `gemma4:12b`. Without the context limit, long sessions are cut off.
- OpenCode asks before it acts (`cli.json`, `"permissions": "prompt"`). Keep it that way.
- Why these models: [local-model-eval.md](local-model-eval.md).

## Rules folder
The Mac holds the one master of `~/Downloads/40k-core-rules-text`. Change files only there. After a change, `tools/rules.py send <device>` on the Mac packs the folder and sends it with Tailscale from device to device: it is in no cloud and no repo. The package lands in Downloads. `tools/stack.sh up` puts it in place, or by hand: `python tools/rules.py unpack`, and `python tools/rules.py status` to see which one is there. Files of your own are never overwritten without `--replace`.

## Work for the Mac
Qwen takes one-file tasks from the Mac's runner over Tailscale. The PC needs nothing but Ollama. When it is off, Gemma does them.

## Start-up
- At sign-in, `Ollama.lnk` in the Startup folder runs `ollama serve`, and Docker Desktop starts. Nothing starts before someone signs in.
- No sleep on mains power.

## Not working or missing on this PC
| What | Effect |
| :--- | :--- |
| `tools/claims.py`, `run_task.py`, `run_tasks.py` and `usage.py` are Unix only (`fcntl`), and `python3` opens the Microsoft Store stub (Python 3.14 is installed as `python.exe` only) | No agent hooks, no runner and no pre-commit check. Commit on the Mac, or run `git commit` in a Linux container so the check still runs |
| Cline | `tools/run_task.py` cannot run a local model task here |
| devtunnel | `tools/tunnel.sh` cannot run here |
| Tried end to end | A reboot is not tried yet. From the Mac, Ollama answers over Tailscale; SSH is refused until the Mac's key is added |
