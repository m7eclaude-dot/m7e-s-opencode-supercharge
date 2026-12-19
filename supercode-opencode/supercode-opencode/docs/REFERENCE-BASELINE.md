# Reference baseline

This first release deliberately builds on public, documented patterns rather than claiming novelty for every individual technique.

| Area | Reference | What Supercode takes from it | Boundary |
|---|---|---|---|
| Native skill delivery | [OpenCode Skills documentation](https://opencode.ai/docs/skills/) | Directory-based `SKILL.md`, on-demand loading, colocated scripts/references | Skill instructions do not create tools or change model capability. |
| OpenCode extensibility | [OpenCode plugin server docs](https://opencode.ai/docs/build/plugins/server/) | Clear separation between skill instructions and optional tool/plugin capabilities | This release is a skill + local scripts, not an always-on plugin. |
| Real-world coding evaluation | [SWE-bench](https://github.com/SWE-bench/SWE-bench) | Judge code changes with task outcomes and tests, not only prose or code similarity | Full benchmark runs require dedicated infrastructure; the bundled snapshot tool is not SWE-bench. |
| Context efficiency | [OpenCode skill loading behavior](https://opencode.ai/docs/skills/) | Load supporting material only when required; keep the skill itself focused | No claim of guaranteed token savings; compare provider usage under controlled runs. |

## Name collision note

“Supercode” is already used by unrelated public repositories and products. This package therefore uses the descriptive identity **Supercode for OpenCode** and the suggested repository slug `supercode-opencode`. Check name/trademark availability before commercial use or public branding.

## Why this isn't a score engine

Stars, forks, language, file counts, and README feature lists are useful discovery signals but poor proxies for engineering quality. Supercode reports them as metadata, then asks the agent to inspect actual design, tests, license, activity, and task-level outcomes. Unknowns remain unknown.
