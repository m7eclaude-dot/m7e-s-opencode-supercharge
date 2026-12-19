# Supercode for OpenCode

**A lean coding co-pilot skill for OpenCode: plan smarter, spend fewer tokens, build against evidence, and learn from strong public implementations.**

Supercode is a standalone, installable OpenCode skill with optional local Python utilities. It improves the *workflow* around OpenCode rather than claiming to change the underlying model or silently add tools that are not configured.

> **Design principle:** load less, inspect deliberately, verify everything, and compare against evidence—not vibes.

## What it does

- **Smarter engineering loop:** clarify the acceptance criteria, map the smallest relevant part of the codebase, plan a minimal patch, implement, test, review, and summarize.
- **Context and token discipline:** use progressive disclosure, targeted file reads, bounded command output, concise checkpoints, and a small context budget. The skill itself is loaded on demand by OpenCode.
- **Repository intelligence:** produce a safe metadata snapshot of a project without uploading source files.
- **Online reference research:** search public GitHub repositories by high-level technology/problem keywords, inspect metadata and documentation, and compare patterns with source links and licenses.
- **Evidence-based comparison:** separate measured facts (tests, file counts, build/runtime measurements) from qualitative judgments (architecture, UX, maintainability). No fake universal score.
- **Safer changes:** preserve user data, avoid running untrusted code, inspect licenses, never expose secrets, and ask before destructive or externally visible actions.

## Install

### Global install (recommended)

Clone this repository, then run:

```bash
bash install.sh
```

This copies the `supercode/` skill folder to `~/.config/opencode/skills/supercode`. Restart OpenCode or start a new session, then invoke it with:

```text
@supercode
```

### Project-only install

```bash
bash install.sh --project /path/to/your/project
```

The skill is copied to `.opencode/skills/supercode` in that project.

### Windows PowerShell

```powershell
.\install.ps1
# or
.\install.ps1 -ProjectPath C:\path\to\project
```

The installer refuses to overwrite an existing installation unless `--force` / `-Force` is provided.

## Quick start

Inside OpenCode, try:

```text
@supercode Audit this project, identify the top three engineering risks, and propose the smallest high-impact improvement. Do not edit files until you show me the plan.
```

```text
@supercode Find strong public projects solving a similar problem. Compare their architecture and trade-offs with this repo, cite sources, and recommend ideas worth adapting. Do not copy code or run downloaded projects.
```

```text
@supercode Implement the requested feature with the smallest safe patch. Track the baseline and final checks, and explain what changed.
```

## Optional local utilities

Requires Python 3.10+ and uses only the standard library.

From this repository:

```bash
# Summarize repository structure without printing source contents
python supercode/scripts/repo_snapshot.py --root . --output /tmp/supercode-before.json

# Estimate the size of a prompt or text file. This is approximate unless tiktoken is installed.
python supercode/scripts/estimate_tokens.py README.md

# Search public GitHub repository metadata using a high-level query
python supercode/scripts/github_research.py "fastapi background jobs" --limit 8 --format markdown

# Compare two snapshots
python supercode/scripts/compare_snapshots.py /tmp/supercode-before.json /tmp/supercode-after.json

# Log actual provider usage for a baseline and Supercode run
python supercode/scripts/usage_ledger.py record --task "issue-42" --mode baseline --input-tokens 12000 --output-tokens 1500 --model "your-model"
python supercode/scripts/usage_ledger.py record --task "issue-42" --mode supercode --input-tokens 9000 --output-tokens 1300 --model "your-model"
python supercode/scripts/usage_ledger.py report
```

`github_research.py` sends only the search query to GitHub's public repository search API. It does not upload source code, clone repositories, execute code, or bypass rate limits. Set `GITHUB_TOKEN` to use your own GitHub token and higher API limits. Review candidate repositories, their actual licenses, activity, and documentation before relying on them.

### Token estimates are not provider billing

The estimator uses `tiktoken` when explicitly requested and installed; otherwise it uses a rough character-based estimate. Neither is a substitute for provider-reported usage. Supercode does not claim a fixed percentage of token savings. Measure the same task, model, tool access, and acceptance tests before and after a workflow change.

## What Supercode cannot do by itself

A skill is reusable instructions plus optional local resources. It does not install new OpenCode tools, grant network access, select a model, or alter model capabilities. Online research requires an available web-search tool, GitHub MCP integration, or the included GitHub metadata utility with network access. Agent delegation is optional and should only be used when the active OpenCode setup exposes it.

## Project layout

```text
supercode-opencode/
├── supercode/
│   ├── SKILL.md
│   ├── references/
│   │   ├── engineering-checklist.md
│   │   ├── research-and-comparison.md
│   │   └── token-efficiency.md
│   └── scripts/
│       ├── compare_snapshots.py
│       ├── estimate_tokens.py
│       ├── github_research.py
│       └── repo_snapshot.py
├── docs/
├── tests/
├── install.sh
└── install.ps1
```

## Validation

```bash
python -m unittest discover -s tests -v
python supercode/scripts/repo_snapshot.py --root . >/dev/null
```

## Research foundations

Supercode adopts OpenCode's documented directory-based `SKILL.md` discovery and on-demand skill loading. For realistic coding evaluation, it points to execution-based approaches such as [SWE-bench](https://github.com/SWE-bench/SWE-bench), rather than treating README similarity or star counts as proof of code quality. See [docs/REFERENCE-BASELINE.md](docs/REFERENCE-BASELINE.md).

## License

MIT. See [LICENSE](LICENSE).
