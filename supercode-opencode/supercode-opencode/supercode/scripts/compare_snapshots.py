#!/usr/bin/env python3
"""Compare two metadata-only repository snapshots; no composite quality score."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

METRICS = ("file_count", "total_bytes", "test_file_count", "manifest_count")


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read valid JSON snapshot {path}: {exc}") from exc
    if data.get("schema_version") != 1 or not isinstance(data.get("summary"), dict):
        raise ValueError(f"unsupported snapshot schema: {path}")
    return data


def render(before: dict, after: dict) -> str:
    left, right = before["summary"], after["summary"]
    lines = ["# Supercode repository snapshot comparison", "", f"Baseline: `{before.get('root_name', 'unknown')}`", f"Current: `{after.get('root_name', 'unknown')}`", "", "| Metric | Baseline | Current | Change |", "|---|---:|---:|---:|"]
    for key in METRICS:
        a, b = int(left.get(key, 0)), int(right.get(key, 0))
        delta = b - a
        suffix = " bytes" if key == "total_bytes" else ""
        lines.append(f"| {key.replace('_', ' ')} | {a}{suffix} | {b}{suffix} | {delta:+d}{suffix} |")
    lang_a, lang_b = before.get("languages", {}), after.get("languages", {})
    languages = sorted(set(lang_a) | set(lang_b))
    if languages:
        lines += ["", "## Language file counts", "", "| Language | Baseline | Current |", "|---|---:|---:|"]
        for language in languages:
            lines.append(f"| {language} | {lang_a.get(language, 0)} | {lang_b.get(language, 0)} |")
    lines += ["", "> These are structural counts only. More files, fewer bytes, or more test-named files do not prove better quality. Pair this report with test results, review, security checks, and task-level benchmarks.", ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = render(load(args.baseline), load(args.current))
    except ValueError as exc:
        parser.error(str(exc))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
