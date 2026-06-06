from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from oss_readiness.checks import run_checks
from oss_readiness.cli import main


class ReadinessChecksTest(unittest.TestCase):
    def test_complete_repository_scores_100(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _write_complete_repo(repo)

            report = run_checks(repo)

            self.assertEqual(report.score, 100)
            self.assertFalse(report.has_failures)

    def test_missing_required_files_reports_failures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "README.md").write_text("short", encoding="utf-8")

            report = run_checks(repo)
            statuses = {result.name: result.status for result in report.results}

            self.assertEqual(statuses["README"], "warn")
            self.assertEqual(statuses["License"], "fail")
            self.assertLess(report.score, 50)

    def test_json_output_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _write_complete_repo(repo)

            from io import StringIO
            from unittest.mock import patch

            output = StringIO()
            with patch("sys.stdout", output):
                exit_code = main([str(repo), "--format", "json"])

            self.assertEqual(exit_code, 0)
            payload = json.loads(output.getvalue())
            self.assertEqual(payload["score"], 100)

    def test_fail_under_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "README.md").write_text("short", encoding="utf-8")

            from io import StringIO
            from unittest.mock import patch

            with patch("sys.stdout", StringIO()):
                self.assertEqual(main([str(repo), "--fail-under", "80"]), 1)


def _write_complete_repo(repo: Path) -> None:
    (repo / "README.md").write_text("A useful README.\n" * 40, encoding="utf-8")
    (repo / "LICENSE").write_text("MIT", encoding="utf-8")
    (repo / "CONTRIBUTING.md").write_text("How to contribute", encoding="utf-8")
    (repo / "SECURITY.md").write_text("How to report security issues", encoding="utf-8")
    (repo / "CODE_OF_CONDUCT.md").write_text("Be kind", encoding="utf-8")
    (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
    (repo / "tests").mkdir()
    workflow_dir = repo / ".github" / "workflows"
    workflow_dir.mkdir(parents=True)
    (workflow_dir / "ci.yml").write_text("name: CI\n", encoding="utf-8")
