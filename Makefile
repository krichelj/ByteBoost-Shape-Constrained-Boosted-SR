.PHONY: all description abstract pdf clean check-latex lint format types test precommit check

SHELL := /bin/bash

all pdf:
	bash scripts/compile.sh all

description abstract:
	bash scripts/compile.sh $@

clean:
	bash scripts/compile.sh clean

# From-scratch LaTeX quality gate over both documents (0 errors, 0 warnings,
# 0 overfull boxes).
check-latex:
	bash scripts/check-latex.sh

# Python quality gates
lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

types:
	uv run mypy src/ tests/

# The LaTeX fixtures dominate (each a few seconds); more than 8 workers costs
# more in start-up than the suite takes.
test:
	uv run pytest -n auto --maxprocesses 8 -v

# The same hooks the local pre-commit runs (shellcheck, whitespace, YAML/TOML,
# private keys, large files), so local hooks and CI agree.
precommit:
	uv run pre-commit run --all-files --show-diff-on-failure

# Run all quality gates (LaTeX + Python + pre-commit hooks); CI runs each one.
check: check-latex lint types test precommit
