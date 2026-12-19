# ByteBoost 2026

**Shape-Constrained Boosted Symbolic Regression for Interpretable Neural Scaling Laws: A Cross-Testbed Investigation**

Workshop project for [ByteBoost 2026](https://www.stonybrook.edu/ookami/ByteBoost.php) (ACCESS cyberinfrastructure testbeds; URL path is historical). Discover neural scaling-law formulas with symbolic regression, while certifying physical priors (A1–A5: monotonicity, diminishing returns, irreducible floor, power-law decay, graceful saturation) via interval-arithmetic forward-mode AD, across Cerebras CS-3 (Neocortex) pretraining and AmpereOne (AMA27) search.

## Documents

- [Project description](documents/description/byteboost_project_description.pdf)
- [HPC allocation abstract](documents/abstract/byteboost_abstract.pdf)

## Student skeleton

Implement the method in [`src/`](src/), organized into five packages (`scaling`, `constraints`, `search`, `modeling`, `systems`). Stubs use the description’s notation and raise `NotImplementedError`; see [`src/README.md`](src/README.md) for the full map and suggested order.

Run Python from the repository root so imports like `from src.scaling.setup…` resolve.

## Structure

| Path | What it holds |
|---|---|
| `documents/` | The LaTeX deliverables, each with its committed PDF |
| `documents/description/` | Project description source, bibliography and PDF (`documents/description/history/`: older copies) |
| `documents/abstract/` | One-page HPC allocation abstract |
| `src/` | Student skeleton, five packages (see [`src/README.md`](src/README.md)): `src/scaling/` setup and datasets, `src/constraints/` axioms, certificates and guarantee, `src/search/` stage 0, residuals, soft SR (sole) and Algorithm 1, `src/modeling/` LM architecture and pretraining, `src/systems/` HPC profiling and deliverables pipeline |
| `tests/` | Falsifiable tests mirroring the components: `tests/config/` (Python pin, CI parity with `make check`, README budget), `tests/constraints/`, `tests/scaling/`, `tests/scripts/` (LaTeX gate and build script tests with hostile fixtures; appendix naming in the committed PDF), `tests/search/` |
| `scripts/` | LaTeX build and gate scripts (see [`scripts/README.md`](scripts/README.md)) |
| `.github/workflows/` | CI quality gates and the own-runners guard |
| `.agents/rules/` | Antigravity IDE workspace rules |
| `.tasks/` | Task board: `board.json` ledger and the `dashboard.html` rendered from it |

Top-level files: `Makefile` (`make` builds both PDFs, `make check` runs LaTeX, Python and pre-commit
gates), `pyproject.toml` (uv project and dependency groups), `.python-version` (the pinned
interpreter), `ruff.toml` (pinned Ruff settings), `AGENTS.md` (rules for AI coding assistants).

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
