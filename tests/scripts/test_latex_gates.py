"""Hostile tests for scripts/check-latex.sh and scripts/compile.sh.

Each broken fixture is a document a careless edit could produce; the gate must
reject it with exit 1 and name the problem. The clean fixture must pass, so a
gate that rejects everything fails too.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

PREAMBLE = "\\documentclass{article}\n\\begin{document}\n"
END = "\n\\end{document}\n"


def _run(
    script: Path, *args: str, cwd: Path | None = None, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(script), *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=cwd,
        env=env,
        timeout=300,
    )


def _doc(tmp_path: Path, body: str, bib: str | None = None) -> Path:
    tex = tmp_path / "doc.tex"
    tex.write_text(PREAMBLE + body + END, encoding="utf-8")
    if bib is not None:
        (tmp_path / "refs.bib").write_text(bib, encoding="utf-8")
    return tex


@pytest.fixture
def check_latex(repo_root: Path) -> Path:
    return repo_root / "scripts" / "check-latex.sh"


@pytest.fixture
def compile_sh(repo_root: Path) -> Path:
    return repo_root / "scripts" / "compile.sh"


def test_clean_document_passes(tmp_path: Path, check_latex: Path) -> None:
    result = _run(check_latex, str(_doc(tmp_path, "A clean sentence.\\label{x} See~\\ref{x}.")))
    assert result.returncode == 0, result.stdout
    assert "OK: doc compiled cleanly" in result.stdout


@pytest.mark.parametrize(
    ("body", "bib", "marker"),
    [
        pytest.param("See \\ref{sec:missing}.", None, "LaTeX Warning:", id="undefined-ref"),
        pytest.param("\\parbox{1cm}{Antidisestablishmentarianism}", None, "Overfull \\hbox", id="overfull"),
        pytest.param("\\undefinedmacro", None, "LaTeX build did not complete", id="tex-error"),
        pytest.param(
            "\\cite{a}\\bibliographystyle{plain}\\bibliography{refs}",
            "@article{a, author={A. Author}, title={T}, year={2020}}\n",
            "BibTeX warnings/errors",
            id="bibtex-warning",
        ),
    ],
)
def test_broken_document_is_rejected(
    tmp_path: Path, check_latex: Path, body: str, bib: str | None, marker: str
) -> None:
    result = _run(check_latex, str(_doc(tmp_path, body, bib)))
    assert result.returncode == 1, result.stdout
    assert "REJECTED (doc)" in result.stdout
    assert marker in result.stdout


def test_one_bad_root_fails_the_whole_run(tmp_path: Path, check_latex: Path) -> None:
    good = tmp_path / "good"
    bad = tmp_path / "bad"
    good.mkdir()
    bad.mkdir()
    result = _run(check_latex, str(_doc(good, "Fine.")), str(_doc(bad, "See \\ref{nope}.")))
    assert result.returncode == 1, result.stdout
    assert "OK: doc compiled cleanly" in result.stdout
    assert "REJECTED (doc)" in result.stdout


def test_user_latexmkrc_cannot_hide_warnings(tmp_path: Path, check_latex: Path) -> None:
    """A ~/.latexmkrc that moves the log to build/ (as one CI host's does) must not blind the gate."""
    home = tmp_path / "home"
    home.mkdir()
    (home / ".latexmkrc").write_text("$out_dir = 'build';\n$aux_dir = 'build';\n", encoding="utf-8")
    doc_dir = tmp_path / "doc"
    doc_dir.mkdir()
    env = {**os.environ, "HOME": str(home)}
    result = _run(check_latex, str(_doc(doc_dir, "See \\ref{nope}.")), env=env)
    assert result.returncode == 1, result.stdout
    assert "LaTeX Warning:" in result.stdout


def test_missing_root_is_rejected(tmp_path: Path, check_latex: Path) -> None:
    result = _run(check_latex, str(tmp_path / "absent.tex"))
    assert result.returncode == 1
    assert "no such LaTeX root" in result.stdout


def _committed_roots(repo_root: Path) -> list[str]:
    """Every committed deliverable PDF under documents/, outside history/."""
    return sorted(
        str(pdf.with_suffix(".tex").relative_to(repo_root))
        for pdf in (repo_root / "documents").rglob("*.pdf")
        if "history" not in pdf.parts
    )


def test_every_deliverable_is_gated_and_buildable(repo_root: Path) -> None:
    """Each committed PDF's source is a default root of the gate and of compile.sh."""
    roots = _committed_roots(repo_root)
    assert len(roots) >= 2, roots
    check = (repo_root / "scripts" / "check-latex.sh").read_text(encoding="utf-8")
    build = (repo_root / "scripts" / "compile.sh").read_text(encoding="utf-8")
    for root in roots:
        assert f'"{root}"' in check, f"check-latex.sh does not gate {root}"
        tex = Path(root)
        assert f'"{tex.stem}"' in build, f"compile.sh cannot build {root}"


def test_compile_rejects_unknown_target(compile_sh: Path) -> None:
    result = _run(compile_sh, "bogus")
    assert result.returncode == 1
    assert "Usage:" in result.stderr


def _mini_repo(repo_root: Path, tmp_path: Path) -> Path:
    """A copy of scripts/ and documents/ (no history) to build and clean in."""
    shutil.copytree(repo_root / "scripts", tmp_path / "scripts")
    shutil.copytree(repo_root / "documents", tmp_path / "documents", ignore=shutil.ignore_patterns("history"))
    return tmp_path


DESC_PDF = Path("documents/description/byteboost_project_description.pdf")
ABS_PDF = Path("documents/abstract/byteboost_abstract.pdf")


@pytest.mark.parametrize(
    ("target", "built", "untouched"),
    [
        pytest.param("abstract", [ABS_PDF], [DESC_PDF], id="abstract"),
        pytest.param("description", [DESC_PDF], [ABS_PDF], id="description"),
        pytest.param("all", [DESC_PDF, ABS_PDF], [], id="all"),
    ],
)
def test_compile_target_builds_exactly_its_pdfs(
    repo_root: Path, tmp_path: Path, target: str, built: list[Path], untouched: list[Path]
) -> None:
    """Each build target writes its PDFs and leaves the other document alone."""
    mini = _mini_repo(repo_root, tmp_path)
    for rel in built:
        (mini / rel).unlink()
    for rel in untouched:
        (mini / rel).write_bytes(b"sentinel")
    result = _run(mini / "scripts" / "compile.sh", target)
    assert result.returncode == 0, result.stdout[-2000:]
    for rel in built:
        assert (mini / rel).read_bytes().startswith(b"%PDF"), rel
    for rel in untouched:
        assert (mini / rel).read_bytes() == b"sentinel", f"{target} rebuilt {rel}"


def test_compile_clean_removes_aux_and_keeps_pdfs(repo_root: Path, tmp_path: Path) -> None:
    mini = _mini_repo(repo_root, tmp_path)
    aux = [
        mini / "documents" / "description" / "byteboost_project_description.aux",
        mini / "documents" / "description" / "byteboost_project_description.blg",
        mini / "documents" / "abstract" / "byteboost_abstract.log",
    ]
    for f in aux:
        f.write_text("stale", encoding="utf-8")
    pdfs = sorted(mini.joinpath("documents").rglob("*.pdf"))
    result = _run(mini / "scripts" / "compile.sh", "clean")
    assert result.returncode == 0, result.stderr
    assert not [f for f in aux if f.exists()]
    assert pdfs and all(p.is_file() for p in pdfs)
    assert re.search(r"PDFs kept", result.stdout)
