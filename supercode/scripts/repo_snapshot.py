#!/usr/bin/env python3
"""Create a metadata-only repository snapshot without printing source contents."""
from __future__ import annotations
import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "env", "node_modules",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".next",
    ".nuxt", "dist", "build", "coverage", "vendor", "target", "out",
}
SECRET_NAMES = {".env", ".npmrc", ".pypirc", "id_rsa", "id_ed25519", "credentials", "secrets.json"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".kdbx"}
LANGUAGES = {
    ".py": "Python", ".pyi": "Python", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".java": "Java", ".kt": "Kotlin", ".go": "Go", ".rs": "Rust", ".rb": "Ruby",
    ".php": "PHP", ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C",
    ".h": "C/C++", ".hpp": "C++", ".swift": "Swift", ".dart": "Dart", ".scala": "Scala",
    ".sh": "Shell", ".ps1": "PowerShell", ".html": "HTML", ".css": "CSS",
    ".scss": "SCSS", ".vue": "Vue", ".svelte": "Svelte", ".sql": "SQL",
    ".md": "Markdown", ".mdx": "MDX", ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
    ".toml": "TOML", ".xml": "XML", ".graphql": "GraphQL", ".proto": "Protocol Buffers",
}
MANIFESTS = {
    "package.json", "pyproject.toml", "requirements.txt", "Pipfile", "Cargo.toml",
    "go.mod", "pom.xml", "build.gradle", "build.gradle.kts", "Gemfile", "composer.json",
    "pubspec.yaml", "mix.exs", "deno.json", "bun.lockb", "bun.lock", "pnpm-lock.yaml",
    "yarn.lock", "package-lock.json", "Makefile", "justfile",
}
TEST_MARKERS = ("test", "tests", "spec", "specs", "__tests__")
MAX_FILE_BYTES = 1_000_000


def is_secret_path(path: Path) -> bool:
    name = path.name.lower()
    if name in SECRET_NAMES or name.startswith(".env.") and name != ".env.example":
        return True
    if path.suffix.lower() in SECRET_SUFFIXES:
        return True
    return False


def scan(root: Path) -> dict:
    root = root.resolve()
    files = []
    languages: Counter[str] = Counter()
    manifests = []
    test_files = 0
    skipped_large = 0
    skipped_secret = 0
    total_bytes = 0

    for current, dirs, names in os.walk(root, followlinks=False):
        current_path = Path(current)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (current_path / d).is_symlink())
        for name in sorted(names):
            path = current_path / name
            if path.is_symlink() or is_secret_path(path):
                skipped_secret += 1
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size > MAX_FILE_BYTES:
                skipped_large += 1
                continue
            rel = path.relative_to(root).as_posix()
            total_bytes += size
            ext = path.suffix.lower()
            if ext in LANGUAGES:
                languages[LANGUAGES[ext]] += 1
            parts = {p.lower() for p in path.parts}
            stem = path.stem.lower()
            if any(marker in parts for marker in TEST_MARKERS) or stem.startswith("test_") or stem.endswith("_test") or stem.endswith(".test") or stem.endswith(".spec"):
                test_files += 1
            if name in MANIFESTS:
                manifests.append(rel)
            files.append({"path": rel, "bytes": size, "extension": ext or "[no extension]"})

    files.sort(key=lambda item: (-item["bytes"], item["path"]))
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "root_name": root.name,
        "summary": {
            "file_count": len(files),
            "total_bytes": total_bytes,
            "test_file_count": test_files,
            "manifest_count": len(manifests),
            "skipped_large_files": skipped_large,
            "skipped_secret_or_symlink_entries": skipped_secret,
        },
        "languages": dict(sorted(languages.items(), key=lambda item: (-item[1], item[0]))),
        "manifests": sorted(manifests),
        "largest_files": files[:15],
        "notes": [
            "Metadata-only inventory; source contents are not included.",
            "Counts are structural signals, not a measure of code quality.",
            "Secret-like paths, symlinks, generated/vendor directories, and files over 1 MB are skipped.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Repository root (default: current directory)")
    parser.add_argument("--output", help="Write JSON to this path instead of stdout")
    args = parser.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    result = scan(root)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
