#!/usr/bin/env python3
"""Estimate text tokens; exact tokenization is optional and requires tiktoken."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys


def estimate(text: str, exact: bool = False) -> tuple[int, str]:
    if exact:
        try:
            import tiktoken  # type: ignore
        except ImportError as exc:
            raise RuntimeError("--exact requires the optional 'tiktoken' package") from exc
        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text)), "exact for cl100k_base encoding (not necessarily the active model tokenizer)"
    # Rough heuristic only. Whitespace/code-heavy text can differ significantly.
    return max(1, (len(text) + 3) // 4) if text else 0, "rough estimate: characters / 4"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", help="Text files; omit to read stdin")
    parser.add_argument("--exact", action="store_true", help="Use cl100k_base from optional tiktoken package")
    args = parser.parse_args()
    if args.paths:
        chunks = []
        for raw in args.paths:
            path = Path(raw)
            if not path.is_file():
                parser.error(f"not a file: {path}")
            try:
                chunks.append(path.read_text(encoding="utf-8"))
            except UnicodeDecodeError:
                parser.error(f"not UTF-8 text: {path}")
        text = "\n".join(chunks)
    else:
        text = sys.stdin.read()
    try:
        count, method = estimate(text, args.exact)
    except RuntimeError as exc:
        parser.error(str(exc))
    print(f"characters: {len(text)}")
    print(f"tokens: {count}")
    print(f"method: {method}")
    print("note: do not use this estimate as provider billing or usage data")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
