from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    message: str
    points: int
    max_points: int

    @property
    def passed(self) -> bool:
        return self.status == "pass"


@dataclass(frozen=True)
class ReadinessReport:
    root: Path
    results: tuple[CheckResult, ...]

    @property
    def score(self) -> int:
        earned = sum(result.points for result in self.results)
        possible = sum(result.max_points for result in self.results)
        if possible == 0:
            return 0
        return round((earned / possible) * 100)

    @property
    def has_failures(self) -> bool:
        return any(result.status == "fail" for result in self.results)


def run_checks(root: Path | str) -> ReadinessReport:
    repo = Path(root).resolve()
    if not repo.exists():
        raise FileNotFoundError(f"Repository path does not exist: {repo}")
    if not repo.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {repo}")

    results = (
        _check_readme(repo),
        _check_license(repo),
        _check_contributing(repo),
        _check_security_policy(repo),
        _check_code_of_conduct(repo),
        _check_ci(repo),
        _check_tests(repo),
        _check_gitignore(repo),
        _check_package_metadata(repo),
    )
    return ReadinessReport(root=repo, results=results)


def _check_readme(repo: Path) -> CheckResult:
    readme = _first_existing(repo, ("README.md", "README.rst", "README.txt"))
    if readme is None:
        return CheckResult("README", "fail", "No README file found.", 0, 20)

    text = _safe_read_text(readme)
    if len(text.strip()) < 300:
        return CheckResult(
            "README",
            "warn",
            f"{readme.name} exists but is very short.",
            10,
            20,
        )

    return CheckResult(
        "README",
        "pass",
        f"{readme.name} has enough content to orient contributors.",
        20,
        20,
    )


def _check_license(repo: Path) -> CheckResult:
    license_file = _first_existing(repo, ("LICENSE", "LICENSE.md", "COPYING"))
    if license_file is None:
        return CheckResult("License", "fail", "No license file found.", 0, 15)
    return CheckResult("License", "pass", f"{license_file.name} found.", 15, 15)


def _check_contributing(repo: Path) -> CheckResult:
    guide = _first_existing(repo, ("CONTRIBUTING.md", ".github/CONTRIBUTING.md"))
    if guide is None:
        return CheckResult(
            "Contributing guide",
            "warn",
            "No contributing guide found.",
            0,
            10,
        )
    return CheckResult(
        "Contributing guide",
        "pass",
        f"{guide.relative_to(repo)} found.",
        10,
        10,
    )


def _check_security_policy(repo: Path) -> CheckResult:
    policy = _first_existing(repo, ("SECURITY.md", ".github/SECURITY.md"))
    if policy is None:
        return CheckResult("Security policy", "warn", "No security policy found.", 0, 10)
    return CheckResult(
        "Security policy",
        "pass",
        f"{policy.relative_to(repo)} found.",
        10,
        10,
    )


def _check_code_of_conduct(repo: Path) -> CheckResult:
    code = _first_existing(repo, ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"))
    if code is None:
        return CheckResult("Code of conduct", "warn", "No code of conduct found.", 0, 5)
    return CheckResult(
        "Code of conduct",
        "pass",
        f"{code.relative_to(repo)} found.",
        5,
        5,
    )


def _check_ci(repo: Path) -> CheckResult:
    workflow_dir = repo / ".github" / "workflows"
    workflows = sorted(workflow_dir.glob("*.yml")) + sorted(workflow_dir.glob("*.yaml"))
    if not workflows:
        return CheckResult("CI", "warn", "No GitHub Actions workflow found.", 0, 10)
    return CheckResult("CI", "pass", f"{len(workflows)} workflow file(s) found.", 10, 10)


def _check_tests(repo: Path) -> CheckResult:
    test_paths = [repo / "tests", repo / "test"]
    if any(path.is_dir() for path in test_paths):
        return CheckResult("Tests", "pass", "Test directory found.", 10, 10)
    return CheckResult("Tests", "warn", "No test directory found.", 0, 10)


def _check_gitignore(repo: Path) -> CheckResult:
    if (repo / ".gitignore").is_file():
        return CheckResult(".gitignore", "pass", ".gitignore found.", 5, 5)
    return CheckResult(".gitignore", "warn", ".gitignore is missing.", 0, 5)


def _check_package_metadata(repo: Path) -> CheckResult:
    metadata_files = (
        "pyproject.toml",
        "package.json",
        "Cargo.toml",
        "go.mod",
        "Gemfile",
        "composer.json",
    )
    metadata = _first_existing(repo, metadata_files)
    if metadata is None:
        return CheckResult(
            "Package metadata",
            "warn",
            "No common package metadata file found.",
            0,
            15,
        )
    return CheckResult(
        "Package metadata",
        "pass",
        f"{metadata.name} found.",
        15,
        15,
    )


def _first_existing(repo: Path, candidates: tuple[str, ...]) -> Path | None:
    for candidate in candidates:
        path = repo / candidate
        if path.is_file():
            return path
    return None


def _safe_read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")
