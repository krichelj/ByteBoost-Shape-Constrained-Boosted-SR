"""The committed description PDF names its appendices "Appendix", never "Section".

Newer cleveref renders a reference to an appendix \\section as "Section B"
unless the appendix counters are aliased (\\crefalias after \\appendix); a
rebuild with a newer TeX Live once shipped 15 such references.
"""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader


def _text(pdf: Path) -> str:
    return " ".join(page.extract_text() or "" for page in PdfReader(pdf).pages)


def test_appendix_references_say_appendix(description_dir: Path) -> None:
    text = re.sub(r"\s+", " ", _text(description_dir / "byteboost_project_description.pdf"))
    wrong = sorted(set(re.findall(r"\bSections? [A-E](?:\.\d+)?\b", text)))
    assert not wrong, f"appendix references rendered as sections: {wrong}"
    assert re.search(r"\bAppendix [A-E]\b", text), "no 'Appendix X' reference found"


def test_appendix_counters_are_aliased(description_dir: Path) -> None:
    tex = (description_dir / "byteboost_project_description.tex").read_text(encoding="utf-8")
    after = tex.split("\\appendix", 1)[1]
    assert "\\crefalias{section}{appendix}" in after
    assert "\\crefalias{subsection}{subappendix}" in after
