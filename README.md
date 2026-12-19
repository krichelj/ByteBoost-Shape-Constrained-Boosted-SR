# ByteBoost 2026

**Shape-Constrained Boosted Symbolic Regression for Interpretable Neural Scaling Laws: A Cross-Testbed Investigation**

Workshop project for [ByteBoost 2026](https://www.stonybrook.edu/ookami/ByteBoost.php) (ACCESS cyberinfrastructure testbeds; URL path is historical). Discover neural scaling-law formulas with symbolic regression, while certifying physical priors (A1–A5: monotonicity, diminishing returns, irreducible floor, power-law decay, graceful saturation) via interval-arithmetic forward-mode AD, across Cerebras CS-3 (Neocortex) pretraining and AmpereOne (AMA27) search.

## Documents

- [Project description](documents/description/byteboost_project_description.pdf)
- [HPC allocation abstract](documents/abstract/byteboost_abstract.pdf)

## Student skeleton

Implement the method in [`src/`](src/), organized into five packages (`scaling`, `constraints`, `search`, `modeling`, `systems`). Stubs use the description’s notation and raise `NotImplementedError`; see [`src/README.md`](src/README.md) for the full map and suggested order.

Run Python from the repository root so imports like `from src.scaling.setup…` resolve.

## Repository layout

```
documents/description/   # LaTeX source, bibliography, committed PDF (history/: older copies)
documents/abstract/      # one-page HPC allocation abstract
src/                     # student skeleton (5 packages, see src/README.md)
  scaling/               # setup + datasets
  constraints/           # axioms, certificates, guarantee
  search/                # stage-0 / residuals / soft SR (sole) / Algorithm 1
  modeling/              # LM architecture + pretraining
  systems/               # HPC profiling + deliverables pipeline
tests/                   # falsifiable tests mirroring component structure
  config/                # Python pin, CI parity with make check, README budget
  constraints/           # interval arithmetic and certificate tests
  scaling/               # constants and domain configuration tests
  scripts/               # LaTeX gate and build script tests (hostile fixtures)
  search/                # operator set and tree tests
scripts/                 # compile.sh, check-latex.sh
.github/workflows/       # GitHub Actions CI quality gates
.agents/rules/           # Antigravity IDE workspace rules
Makefile                 # make (both PDFs) / make check (LaTeX + Python + pre-commit)
pyproject.toml           # uv project definitions and dependency groups
ruff.toml                # pinned Ruff lint and format configurations
AGENTS.md                # operational rules for AI coding assistants
```

## Setup and environment

Python dependencies and virtual environments are managed strictly with [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync --all-groups
```

## Quality gates and testing

Run the full quality gate (LaTeX checks of both documents, Ruff lint/format, Mypy type-checking, the Pytest suite and the pre-commit hooks). CI runs the same targets, one step each:

```bash
make check
```

Individual component gates:

```bash
make test         # or: uv run pytest -n auto --maxprocesses 8 -v
make lint         # or: uv run ruff check . && uv run ruff format --check .
make types        # or: uv run mypy src/ tests/
make check-latex  # or: bash scripts/check-latex.sh  (both documents; pass .tex paths for others)
make precommit    # or: uv run pre-commit run --all-files --show-diff-on-failure
```

To run the hooks on every commit as well: `uv run pre-commit install`.

## Build (LaTeX)

```bash
bash scripts/compile.sh              # both PDFs (or: make)
bash scripts/compile.sh description  # or: make description
bash scripts/compile.sh abstract     # or: make abstract
```

Requires a standard TeX Live / MacTeX install (`pdflatex`, `bibtex`, `latexmk`). Use `make clean` to remove aux files. Both PDFs are tracked deliverables: rebuild and commit each with its `.tex`.

## Related

- Public HF loss / checkpoint baselines (`sec:baselines`): [`leibnitz-lab/colinear_scaling_models`](https://huggingface.co/datasets/leibnitz-lab/colinear_scaling_models); compare *losses*, not original training hardware
- Method: shape-constrained boosted SR with soft IA violation penalties in the GP fitness

## License

[MIT](LICENSE).
