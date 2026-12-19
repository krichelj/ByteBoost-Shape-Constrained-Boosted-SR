"""The interpreter uv builds the venv with must be the one mypy checks against.

mypy parses third-party stubs with ``[tool.mypy] python_version``; numpy 2.x
stubs use the PEP 695 ``type`` statement, which mypy rejects below 3.12. With
no pin, uv took 3.14 while mypy still targeted 3.10, and CI failed on numpy's
stubs before any test ran.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path


def _pinned_minor(repo_root: Path) -> str:
    pin = repo_root / ".python-version"
    assert pin.is_file(), ".python-version is missing; uv would pick any interpreter"
    value = pin.read_text(encoding="utf-8").strip()
    assert re.fullmatch(r"3\.\d+", value), f".python-version must be X.Y, got {value!r}"
    return value


def test_mypy_targets_the_pinned_interpreter(repo_root: Path) -> None:
    """``[tool.mypy] python_version`` must equal ``.python-version``."""
    config = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    assert config["tool"]["mypy"]["python_version"] == _pinned_minor(repo_root)


def test_requires_python_floor_is_the_pin(repo_root: Path) -> None:
    """``requires-python`` must be ``>=`` the pin, so mypy checks the declared floor."""
    config = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    floor = re.fullmatch(r">=\s*(3\.\d+)", config["project"]["requires-python"])
    assert floor, "requires-python must be a plain >=3.Y floor"
    assert floor.group(1) == _pinned_minor(repo_root)


def test_ruff_targets_the_pin(repo_root: Path) -> None:
    """ruff's ``target-version`` must name the pinned interpreter."""
    ruff = tomllib.loads((repo_root / "ruff.toml").read_text(encoding="utf-8"))
    assert ruff["target-version"] == "py" + _pinned_minor(repo_root).replace(".", "")


def test_agent_rules_state_the_pin(repo_root: Path) -> None:
    """The coding rules for agents must name the same floor, and no other."""
    rules = (repo_root / ".agents" / "rules" / "code-standards.md").read_text(encoding="utf-8")
    stated = set(re.findall(r"Python (3\.\d+)\+", rules))
    assert stated == {_pinned_minor(repo_root)}, stated


def test_ci_installs_the_pinned_interpreter(repo_root: Path) -> None:
    """CI must not hardcode an interpreter that disagrees with the pin."""
    ci = (repo_root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    for version in re.findall(r"uv python install[ \t]+([^\s#]+)", ci):
        assert version == _pinned_minor(repo_root), f"ci.yml installs {version}"
