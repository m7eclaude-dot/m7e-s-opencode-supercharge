#!/usr/bin/env python3
"""Search public GitHub repository metadata with a high-level, non-sensitive query."""
from __future__ import annotations
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com/search/repositories"


def search(query: str, limit: int, sort: str) -> list[dict]:
    params = urllib.parse.urlencode({"q": query, "per_page": limit, "sort": sort, "order": "desc"})
    request = urllib.request.Request(f"{API}?{params}", headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "supercode-opencode/1.0",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read(800).decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"GitHub API request failed: {exc}") from exc
    results = []
    for item in payload.get("items", []):
        license_info = item.get("license") or {}
        results.append({
            "full_name": item.get("full_name"),
            "url": item.get("html_url"),
            "description": item.get("description"),
            "language": item.get("language"),
            "stars": item.get("stargazers_count"),
            "forks": item.get("forks_count"),
            "open_issues": item.get("open_issues_count"),
            "license_spdx": license_info.get("spdx_id"),
            "updated_at": item.get("updated_at"),
            "topics": item.get("topics", []),
            "default_branch": item.get("default_branch"),
        })
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="High-level public search query; never paste private source code")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--sort", choices=("stars", "forks", "updated"), default="stars")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    if not 1 <= args.limit <= 30:
        parser.error("--limit must be between 1 and 30")
    try:
        items = search(args.query, args.limit, args.sort)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps({"query": args.query, "searched_at": datetime.now(timezone.utc).isoformat(), "results": items}, indent=2, ensure_ascii=False))
    else:
        print(f"# Public GitHub research: {args.query}\n")
        print(f"Searched at: {datetime.now(timezone.utc).date().isoformat()}\n")
        if not items:
            print("No repositories found.")
        for item in items:
            print(f"## [{item['full_name']}]({item['url']})")
            print(item.get("description") or "No description provided.")
            print(f"- Language: {item.get('language') or 'Unknown'}")
            print(f"- Stars / forks: {item.get('stars', 0)} / {item.get('forks', 0)}")
            print(f"- License (SPDX): {item.get('license_spdx') or 'Not detected — inspect the repository license'}")
            print(f"- Last updated: {item.get('updated_at') or 'Unknown'}\n")
        print("> Discovery metadata is not a quality ranking. Inspect source, tests, security posture, maintenance, and license before comparing.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
