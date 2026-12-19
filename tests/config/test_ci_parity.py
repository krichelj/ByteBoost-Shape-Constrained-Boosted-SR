"""CI must run what `make check` runs, and the guard must watch every workflow."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml


def _check_targets(repo_root: Path) -> set[str]:
    makefile = (repo_root / "Makefile").read_text(encoding="utf-8")
    match = re.search(r"^check:([^\n]*)$", makefile, re.MULTILINE)
    assert match, "Makefile has no `check:` target"
    return set(match.group(1).split())


def _workflows(repo_root: Path) -> dict[str, dict[Any, Any]]:
    return {
        path.name: yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in sorted((repo_root / ".github" / "workflows").glob("*.yml"))
    }


def test_ci_runs_every_make_check_target(repo_root: Path) -> None:
    """Each prerequisite of `make check` is a `make <target>` step in ci.yml."""
    ci = _workflows(repo_root)["ci.yml"]
    ran: set[str] = set()
    for job in ci["jobs"].values():
        for step in job["steps"]:
            match = re.fullmatch(r"make\s+([\w-]+)", str(step.get("run", "")).strip())
            if match:
                ran.add(match.group(1))
    missing = _check_targets(repo_root) - ran
    assert not missing, f"ci.yml never runs: {sorted(missing)}"


def test_make_check_runs_the_precommit_hooks(repo_root: Path) -> None:
    """Local hooks and CI run the same checks (precommit-and-ci rule 1)."""
    assert "precommit" in _check_targets(repo_root)
    makefile = (repo_root / "Makefile").read_text(encoding="utf-8")
    assert re.search(r"^precommit:\n\t.*pre-commit run --all-files", makefile, re.MULTILINE)


def test_guard_lists_every_other_workflow(repo_root: Path) -> None:
    flows = _workflows(repo_root)
    guard = flows.pop("own-runners-guard.yml")
    # PyYAML reads the bare key `on` as True.
    trigger = guard["on"] if "on" in guard else guard[True]
    watched = set(trigger["workflow_run"]["workflows"])
    assert watched == {flow["name"] for flow in flows.values()}


def test_every_job_runs_on_own_runners(repo_root: Path) -> None:
    for name, flow in _workflows(repo_root).items():
        for job_id, job in flow["jobs"].items():
            assert job["runs-on"] == ["self-hosted", "linux"], f"{name}:{job_id}"
