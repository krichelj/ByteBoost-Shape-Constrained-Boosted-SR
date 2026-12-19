"""Layout map and LaTeX label hygiene.

The README's ``## Structure`` table must name every tracked top-level
directory, each top-level directory must say what it holds, and every
equation label in a deliverable must be cited (latex-paper-structure: number
only displays that are cited).
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

DELIVERABLES = [
    "documents/description/byteboost_project_description.tex",
    "documents/abstract/byteboost_abstract.tex",
]


def _top_level_dirs(repo_root: Path) -> set[str]:
    files = subprocess.run(
        ["git", "ls-files"], cwd=repo_root, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    return {f.split("/", 1)[0] for f in files if "/" in f and not f.startswith(".")}


def _structure_section(repo_root: Path) -> str:
    readme = (repo_root / "README.md").read_text(encoding="utf-8")
    match = re.search(r"^## Structure\n(.*?)(?=^## )", readme, re.MULTILINE | re.DOTALL)
    assert match, "README.md has no `## Structure` section"
    return match.group(1)


def test_structure_map_names_every_top_level_dir(repo_root: Path) -> None:
    section = _structure_section(repo_root)
    missing = sorted(d for d in _top_level_dirs(repo_root) if f"`{d}/`" not in section)
    assert not missing, f"## Structure does not name: {missing}"


def test_structure_map_paths_exist(repo_root: Path) -> None:
    for path in re.findall(r"`([\w./-]+/)`", _structure_section(repo_root)):
        assert (repo_root / path).is_dir(), f"## Structure names missing {path}"


def test_every_top_level_dir_documents_itself(repo_root: Path) -> None:
    """A top-level directory holding files directly says what it is for.

    A directory of subdirectories only (``documents/``) is described by the map.
    """
    for d in sorted(_top_level_dirs(repo_root)):
        if not any(p.is_file() for p in (repo_root / d).iterdir()):
            continue
        doc = repo_root / d / "README.md"
        init = repo_root / d / "__init__.py"
        assert doc.is_file() or (init.is_file() and init.read_text(encoding="utf-8").lstrip()), d


def test_every_equation_label_is_cited(repo_root: Path) -> None:
    for rel in DELIVERABLES:
        tex = (repo_root / rel).read_text(encoding="utf-8")
        cited: set[str] = set()
        for group in re.findall(r"\\(?:eqref|ref|cref|Cref)\{([^}]*)\}", tex):
            cited.update(part.strip() for part in group.split(","))
        uncited = sorted(set(re.findall(r"\\label\{(eq:[^}]*)\}", tex)) - cited)
        assert not uncited, f"{rel}: numbered but never cited: {uncited}"
