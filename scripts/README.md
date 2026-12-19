# scripts

Build and quality-gate scripts for the LaTeX deliverables. Run them from anywhere; each resolves
the repository root from its own path. `make` wraps both.

| Script | What it does |
|---|---|
| `compile.sh` | Builds the committed PDFs in place: `all` (default), `description`, `abstract`; `clean` removes aux files and keeps the PDFs. |
| `check-latex.sh` | Rebuilds each LaTeX root from a clean copy of its sources in a temp directory (with `latexmk -norc`, so no user latexmkrc can move the log) and exits 1 on any LaTeX error, warning, over/underfull box or BibTeX warning. With no argument it checks the description and the abstract; `.tex` paths check only those. Exit 2 means latexmk is missing. |

Tests: `tests/scripts/test_latex_gates.py` feeds `check-latex.sh` broken and clean fixtures and
exercises every `compile.sh` target.
