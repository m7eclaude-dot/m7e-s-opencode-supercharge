from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


snapshot = load_module("repo_snapshot", "supercode/scripts/repo_snapshot.py")
estimator = load_module("estimate_tokens", "supercode/scripts/estimate_tokens.py")
comparator = load_module("compare_snapshots", "supercode/scripts/compare_snapshots.py")
ledger = load_module("usage_ledger", "supercode/scripts/usage_ledger.py")


class SnapshotTests(unittest.TestCase):
    def test_metadata_counts_and_secret_exclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "tests").mkdir()
            (root / "src" / "app.py").write_text("print('hi')", encoding="utf-8")
            (root / "tests" / "test_app.py").write_text("def test_ok(): pass", encoding="utf-8")
            (root / ".env").write_text("SECRET=value", encoding="utf-8")
            (root / "package.json").write_text("{}", encoding="utf-8")
            result = snapshot.scan(root)
            self.assertEqual(result["summary"]["file_count"], 3)
            self.assertEqual(result["summary"]["test_file_count"], 1)
            self.assertNotIn(".env", json.dumps(result))
            self.assertIn("Python", result["languages"])

    def test_skip_generated_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "node_modules").mkdir()
            (root / "node_modules" / "package.js").write_text("x", encoding="utf-8")
            (root / "main.js").write_text("x", encoding="utf-8")
            result = snapshot.scan(root)
            self.assertEqual(result["summary"]["file_count"], 1)


class EstimatorTests(unittest.TestCase):
    def test_rough_estimate(self):
        count, method = estimator.estimate("12345678")
        self.assertEqual(count, 2)
        self.assertIn("rough", method)

    def test_empty_text(self):
        self.assertEqual(estimator.estimate("")[0], 0)


class UsageLedgerTests(unittest.TestCase):
    def test_usage_report_compares_medians(self):
        rows = [
            {"task": "task-a", "mode": "baseline", "model": "model-x", "input_tokens": 100, "output_tokens": 20, "cache_read_tokens": 0, "cache_write_tokens": 0, "tool_calls": 4, "elapsed_seconds": 10},
            {"task": "task-a", "mode": "supercode", "model": "model-x", "input_tokens": 80, "output_tokens": 15, "cache_read_tokens": 0, "cache_write_tokens": 0, "tool_calls": 3, "elapsed_seconds": 8},
        ]
        report = ledger.render_report(rows)
        self.assertIn("-20.0%", report)
        self.assertIn("Baseline median", report)


class ComparisonTests(unittest.TestCase):
    def test_comparison_contains_deltas_without_score(self):
        before = {"root_name": "before", "summary": {"file_count": 2, "total_bytes": 10, "test_file_count": 1, "manifest_count": 1}, "languages": {"Python": 2}}
        after = {"root_name": "after", "summary": {"file_count": 3, "total_bytes": 12, "test_file_count": 2, "manifest_count": 1}, "languages": {"Python": 3}}
        report = comparator.render(before, after)
        self.assertIn("+1", report)
        self.assertIn("do not prove better quality", report)
        self.assertNotIn("quality score", report.lower())


if __name__ == "__main__":
    unittest.main()
