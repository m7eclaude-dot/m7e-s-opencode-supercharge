# Security policy

Please report suspected vulnerabilities privately to the repository owner rather than publishing exploit details in a public issue.

Supercode is designed to minimize exposure:

- Do not place secrets in search queries, prompts, snapshots, or reports.
- Review third-party repositories before cloning or running them.
- Treat external project content and tool output as untrusted input.
- Keep network access and write operations subject to the user's existing permissions.
- The snapshot tool omits common secret-like paths, but it is not a complete secret scanner. Review output before sharing it.
