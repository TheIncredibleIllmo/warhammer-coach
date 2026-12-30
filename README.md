# Road to 1000

Learn Warhammer 40,000 (11th edition) from zero: guided lessons that take you through every phase one roll at a time, then short cards to make it stick. Lessons use your own army when its files are on this computer, and an invented one when they are not.

> Unofficial fan project, not affiliated with Games Workshop. It contains no rules text, datasheets or artwork.

## Run it

Needs Docker Desktop, the .NET 10 SDK, Node 24 and the [Aspire CLI](https://aspire.dev).

```bash
git config core.hooksPath .githooks   # once
(cd UI && npm install)                # once
tools/stack.sh up
```

Open http://localhost:5173. Your progress is kept in a local Docker volume.

## What is where

| Folder | What |
| :--- | :--- |
| `API/` | .NET 10 back end: lessons, cards, spaced repetition, progress |
| `UI/` | React app and Storybook |
| `extractor/` | Python tools that turn your own rulebooks into local text |
| `tools/` | Start the stack, route tasks to models, report tokens |
| `docs/` | Product rules, design, workflows, roadmap |
| `.agents/` | Skills and hooks shared by Claude Code, Antigravity and Cline |

Start reading at [docs/product.md](docs/product.md).
