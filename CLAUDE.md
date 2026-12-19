# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

ByteBoost 2026 workshop materials for **Shape-Constrained Boosted Symbolic Regression
for Interpretable Neural Scaling Laws**:

- LaTeX project description (committed PDF is a deliverable)
- Student implementation skeleton under ``src/`` (formal stubs; students fill in)

There is no private reference implementation in this repository. Students work from
the project description and the ``src/`` stubs only.

## Layout

```
documents/
  description/    # project description (.tex, .pdf) + bibliography; history/ = older copies
  abstract/       # one-page HPC allocation abstract (.tex, .pdf), self-contained
src/              # student skeleton, five packages (see src/README.md)
  scaling/        # sec:setup, sec:datasets
  constraints/    # sec:axioms, sec:stage-admiss, sec:guarantee
  search/         # sec:boosting, sec:algorithm, sec:soft
  modeling/       # sec:models, Neocortex pretraining
  systems/        # AMA27/HPC profiling, deliverables pipeline
tests/            # pytest suite mirroring the components (config/, constraints/, scaling/, scripts/, search/)
scripts/          # see scripts/README.md
  compile.sh      # build the description and abstract PDFs
  check-latex.sh  # from-scratch warning-strict check of both documents
.github/workflows/  # ci.yml (every make check target) + own-runners-guard.yml
.tasks/           # task board: board.json ledger + rendered dashboard.html (tasks-jira)
Makefile          # wraps scripts/compile.sh (+ make check)
pyproject.toml    # uv project, dependency groups, mypy and pytest config
.python-version   # pinned interpreter; must equal [tool.mypy] python_version
```

README.md's `## Structure` table is the layout map that the repo-structure gate checks: keep it in step with the tree.

## Build commands

```bash
bash scripts/compile.sh              # both PDFs
bash scripts/compile.sh description  # project description PDF
bash scripts/compile.sh abstract     # HPC allocation abstract PDF
bash scripts/compile.sh clean        # remove aux files; keeps PDFs
```

Or: `make` / `make description` / `make abstract` / `make clean` / `make check`.
`make check` is the required gate (LaTeX of both documents from scratch with no errors or warnings,
ruff, mypy, pytest, pre-commit hooks); CI runs each of its targets as a step.

Requires a standard TeX Live / MacTeX install. After editing a `.tex` file, rebuild and commit the updated PDF alongside the source, since both PDFs are tracked deliverables.

## Document

- `documents/description/byteboost_project_description.tex`: full project description (fields of science, abstract/summary, testbed requirements, technical method with theorems/algorithms, deliverables). Uses natbib + cleveref; cites `byteboost_refs.bib` in the same directory.

## Student skeleton

See `src/README.md` for the description ↔ package map and suggested implementation order. Keep stub comments aligned with project-description notation (`sec:*`, eq. labels, A1–A5, Algorithm 1). Soft IA-penalty search (`sec:soft`) is the sole discovery method; do not reintroduce a hard reject-filter path. Prefer extending stubs over inventing a parallel layout.

## Domain consistency

The requested testbeds are **Neocortex (PSC, Cerebras CS-3)** for pretraining and **AMA27 (Stony Brook, AmpereOne A192-32M Arm cluster)** for the CPU-bound symbolic-regression search. Existing LLM *loss* baselines are the public Hugging Face `colinear_scaling_models` inventory (`sec:baselines`); compare losses, not original training hardware (which is not available to students). Earlier drafts referenced Ookami/A64FX and CS-2; those systems were replaced, so do not reintroduce them except in the historical note explaining AMA27 replaced the retired Ookami. Do not reintroduce GH200/XXXXXXX/EPYC as workshop-available baseline hardware.
