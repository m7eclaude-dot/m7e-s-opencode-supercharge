# Contributing

- Keep the skill compatible with the documented OpenCode `SKILL.md` format.
- Keep optional utilities dependency-free unless a dependency has a clear benefit.
- Never add telemetry, network calls, or background behavior without explicit documentation and opt-in.
- Do not claim token savings without controlled measurements.
- Do not execute code from public reference repositories in CI.
- Add standard-library tests for new scripts and edge cases.
- Keep public comparisons sourced, dated, license-aware, and clear about uncertainty.

Run checks:

```bash
python -m unittest discover -s tests -v
python supercode/scripts/repo_snapshot.py --root . >/dev/null
```
