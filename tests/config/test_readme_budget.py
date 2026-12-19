"""The README stays a short entry point (document-writing: under 10,000 characters)."""

from __future__ import annotations

from pathlib import Path

README_BUDGET = 10_000


def test_readme_under_budget(repo_root: Path) -> None:
    size = len((repo_root / "README.md").read_text(encoding="utf-8"))
    assert size < README_BUDGET, f"README.md is {size} characters (budget {README_BUDGET})"
