# Architecture

Supercode has three intentionally separate layers:

1. **Skill instructions (`supercode/SKILL.md`)** — workflow selection, safety boundaries, context discipline, task framing, verification, and reporting.
2. **On-demand references (`supercode/references/`)** — deeper guidance loaded only for context-heavy, research-heavy, or review-heavy tasks.
3. **Local utilities (`supercode/scripts/`)** — deterministic, optional tools for structural snapshots, rough token estimation, public GitHub metadata discovery, snapshot comparison, and a provider-usage ledger.

No plugin is installed automatically. This prevents an instruction pack from pretending it has capabilities that OpenCode has not been configured to provide. A future companion plugin could expose provider-usage capture, cached research, or project commands, but it should be independently permissioned and opt-in.

## Data boundaries

- Repository snapshot utility emits metadata only and skips common secret paths, symlinks, generated directories, and very large files.
- Token estimator reads only the file paths the user passes to it.
- GitHub search utility sends only an explicit high-level query to GitHub's public search endpoint; it never sends project source.
- No utility clones or executes reference projects.
