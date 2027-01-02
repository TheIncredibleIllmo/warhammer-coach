# Road to 1000

Learn Warhammer 40,000 (11th edition) from zero: guided lessons that take you through every phase one roll at a time, then short cards to make it stick. Lessons use your own army when its files are on this computer, and an invented one when they are not.

> Unofficial fan project, not affiliated with Games Workshop. It contains no rules text, datasheets or artwork.

## Run it

Needs Docker Desktop, the .NET 10 SDK, Node (for npm) and the [Aspire CLI](https://aspire.dev).

```bash
tools/setup.sh      # clones the four repos below into this folder; run it again to update them
tools/stack.sh up
```

Open http://localhost:5173. Your progress is kept in a local Docker volume. The app speaks English and Spanish: it starts in the language of your browser, and Settings changes it.

## What is where
This repo holds what the parts share. The code is in four repos of its own.

| Folder | What |
| :--- | :--- |
| `API/` | .NET 10 back end: lessons, cards, spaced repetition, progress. [Repo](https://github.com/TheIncredibleIllmo/warhammer-coach-api) |
| `UI/` | React app and Storybook. [Repo](https://github.com/TheIncredibleIllmo/warhammer-coach-ui) |
| `e2e/` | Playwright tests on the real app. [Repo](https://github.com/TheIncredibleIllmo/warhammer-coach-e2e) |
| `extractor/` | Python tools that turn your own rulebooks into local text. [Repo](https://github.com/TheIncredibleIllmo/warhammer-coach-extractor) |
| `tools/` | Start the stack, route tasks to models, report tokens |
| `docs/` | Product rules, design, workflows, roadmap |
| `.agents/` | Skills and hooks shared by Claude Code, Antigravity, Codex and Cline |
| `.codex/` | Codex's settings, hooks and roles |

Start reading at [docs/product.md](docs/product.md). The owner's Windows PC: [docs/windows-pc.md](docs/windows-pc.md).
