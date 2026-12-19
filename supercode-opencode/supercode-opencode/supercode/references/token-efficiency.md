# Token efficiency playbook

The goal is not to minimize tokens at any cost. The goal is to minimize **wasted** context while preserving correctness.

## Before reading files

- Inspect the project root and relevant manifests first.
- Search for exact symbols, routes, tests, configuration keys, and callers.
- Read small, relevant ranges rather than entire large files.
- Avoid generated output, lockfiles, minified assets, build directories, vendored dependencies, and binary files unless directly relevant.
- Never paste `.env`, credentials, private keys, access tokens, or user data into model context or search queries.

## During the task

- Keep a compact working note: goal, constraints, files inspected, decisions, tests, and unresolved questions.
- Use command output filters (`head`, `tail`, `grep`, JSON selectors) where available; preserve enough context to interpret results.
- Prefer one targeted command that answers a specific question over several broad exploratory commands.
- Avoid repeatedly re-reading stable files. Revisit only when a change or new finding makes it necessary.
- Ask a clarifying question only when a missing fact changes the implementation materially; otherwise state a safe assumption and continue.
- Do not delegate a task whose overhead is greater than the expected benefit.

## Progressive disclosure

1. Start with the skill and the brief project map.
2. Load only the relevant reference file.
3. Inspect only the required code and tests.
4. Expand exploration only when evidence shows the current scope is insufficient.

## Measure, don't guess

- Use provider-reported input/output/cache token usage whenever the provider exposes it.
- Compare the same task on the same model, repository revision, tool configuration, and acceptance criteria.
- Report input, output, cache-read/cache-write tokens separately when available.
- Count tool calls, retries, wall time, and tests alongside tokens; a shorter answer that causes more retries is not necessarily more efficient.
- Treat `estimate_tokens.py` output as a rough planning estimate, not billing truth.
- Use `scripts/usage_ledger.py` to record provider-reported token and tool-call counts for baseline and Supercode runs.
- Never promise a fixed percentage reduction without controlled measurements.

## Useful baseline protocol

For a repeatable before/after test:

1. Save the task prompt and starting commit SHA.
2. Record model/provider, context settings, installed tools, and test commands.
3. Run the task once without Supercode and once with Supercode under equivalent conditions.
4. Record provider usage, tool calls, elapsed time, changed files, and acceptance-test results.
5. Repeat multiple times if variability is material; report median and range rather than the single best run.
6. Keep failed and partial runs in the dataset; do not cherry-pick.
