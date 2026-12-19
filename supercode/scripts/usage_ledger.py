#!/usr/bin/env python3
"""Record provider-reported usage and compare baseline vs Supercode runs."""
from __future__ import annotations
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

METRICS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "tool_calls", "elapsed_seconds")


def record(args: argparse.Namespace) -> dict:
    entry = {
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "task": args.task,
        "mode": args.mode,
        "model": args.model or "unknown",
        "input_tokens": args.input_tokens,
        "output_tokens": args.output_tokens,
        "cache_read_tokens": args.cache_read_tokens,
        "cache_write_tokens": args.cache_write_tokens,
        "tool_calls": args.tool_calls,
        "elapsed_seconds": args.elapsed_seconds,
        "notes": args.notes or "",
    }
    args.log.parent.mkdir(parents=True, exist_ok=True)
    with args.log.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def load_records(path: Path) -> list[dict]:
    if not path.exists():
        raise ValueError(f"usage log does not exist: {path}")
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON on line {line_number}: {exc}") from exc
        if item.get("mode") not in {"baseline", "supercode"} or not item.get("task"):
            raise ValueError(f"invalid usage record on line {line_number}")
        records.append(item)
    return records


def render_report(records: list[dict]) -> str:
    groups: dict[tuple[str, str], list[dict]] = {}
    for item in records:
        groups.setdefault((str(item["task"]), str(item["mode"])), []).append(item)
    tasks = sorted({task for task, _ in groups})
    lines = ["# Supercode usage report", "", "Provider-reported values are preferred. Keep model, task, repository revision, and tool setup constant for meaningful comparisons.", ""]
    for task in tasks:
        baseline = groups.get((task, "baseline"), [])
        enhanced = groups.get((task, "supercode"), [])
        lines.append(f"## {task}")
        if not baseline or not enhanced:
            lines.append("Baseline and Supercode runs are both required for a before/after comparison.\n")
            continue
        models = {str(x.get("model", "unknown")) for x in baseline + enhanced}
        if len(models) > 1:
            lines.append(f"**Warning:** model identifiers differ across runs: {', '.join(sorted(models))}. Treat the comparison as confounded.\n")
        lines += ["| Metric | Baseline median | Supercode median | Change |", "|---|---:|---:|---:|"]
        for metric in METRICS:
            a = median(float(x.get(metric, 0)) for x in baseline)
            b = median(float(x.get(metric, 0)) for x in enhanced)
            delta = b - a
            change = "n/a" if a == 0 else f"{(delta / a) * 100:+.1f}%"
            unit = "s" if metric == "elapsed_seconds" else ""
            lines.append(f"| {metric.replace('_', ' ')} | {a:g}{unit} | {b:g}{unit} | {change} |")
        lines.append("")
    lines.append("> Token deltas are not proof of better results. Compare acceptance-test outcomes and change quality as well; retain failed runs and repeat when variability matters.")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record", help="append one usage record")
    rec.add_argument("--task", required=True)
    rec.add_argument("--mode", choices=("baseline", "supercode"), required=True)
    rec.add_argument("--input-tokens", type=int, required=True)
    rec.add_argument("--output-tokens", type=int, required=True)
    rec.add_argument("--cache-read-tokens", type=int, default=0)
    rec.add_argument("--cache-write-tokens", type=int, default=0)
    rec.add_argument("--tool-calls", type=int, default=0)
    rec.add_argument("--elapsed-seconds", type=float, default=0)
    rec.add_argument("--model", default="unknown")
    rec.add_argument("--notes", default="")
    rec.add_argument("--log", type=Path, default=Path(".supercode/usage.jsonl"))
    rep = sub.add_parser("report", help="summarize baseline vs Supercode records")
    rep.add_argument("--log", type=Path, default=Path(".supercode/usage.jsonl"))
    rep.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "record":
        for name in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "tool_calls"):
            if getattr(args, name) < 0:
                parser.error(f"{name.replace('_', '-')} cannot be negative")
        if args.elapsed_seconds < 0:
            parser.error("elapsed-seconds cannot be negative")
        item = record(args)
        print(f"Recorded {item['mode']} usage for task '{item['task']}' in {args.log}")
        return 0
    try:
        report = render_report(load_records(args.log))
    except ValueError as exc:
        parser.error(str(exc))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
