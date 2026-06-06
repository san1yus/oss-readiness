from __future__ import annotations

import argparse
import json
from pathlib import Path

from .checks import CheckResult, ReadinessReport, run_checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="oss-ready",
        description="Check whether a repository has basic open-source maintainer signals.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository path to check.")
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format.",
    )
    parser.add_argument(
        "--fail-under",
        type=int,
        default=None,
        metavar="SCORE",
        help="Exit with status 1 when the readiness score is below SCORE.",
    )
    args = parser.parse_args(argv)

    report = run_checks(Path(args.path))

    if args.format == "json":
        print(_format_json(report))
    else:
        print(_format_text(report))

    if args.fail_under is not None and report.score < args.fail_under:
        return 1
    return 0


def _format_text(report: ReadinessReport) -> str:
    rows = [f"OSS readiness score: {report.score}/100", ""]
    for result in report.results:
        label = result.status.upper().ljust(4)
        rows.append(f"{label}  {result.name.ljust(20)} {result.message}")
    return "\n".join(rows)


def _format_json(report: ReadinessReport) -> str:
    payload = {
        "root": str(report.root),
        "score": report.score,
        "checks": [_result_to_json(result) for result in report.results],
    }
    return json.dumps(payload, indent=2, sort_keys=True)


def _result_to_json(result: CheckResult) -> dict[str, object]:
    return {
        "name": result.name,
        "status": result.status,
        "message": result.message,
        "points": result.points,
        "max_points": result.max_points,
    }
