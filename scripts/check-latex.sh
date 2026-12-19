#!/usr/bin/env bash
#
# check-latex.sh: recompile LaTeX documents from source and reject the build
# if it produces ANY LaTeX error, LaTeX/package/class/font warning,
# over/underfull box, or BibTeX warning/error.
#
# Usage:
#   bash scripts/check-latex.sh                 # every committed document
#   bash scripts/check-latex.sh PATH/DOC.tex... # only these roots
#
# With no argument it checks the project description and the HPC abstract.
#
# It deliberately never inspects a committed *.pdf. For each root it copies
# only the source (*.tex/*.bib, plus any local *.bst/*.cls/*.sty) of that
# root's directory into a throwaway temp dir, builds from scratch to
# convergence, and judges the FINAL log plus the BibTeX .blg. The roots are
# independent, so they build concurrently.
#
# Exit 0 = every root clean, 1 = errors/warnings found (or a root missing),
# 2 = toolchain missing.
#
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

DEFAULT_ROOTS=(
  "documents/description/byteboost_project_description.tex"
  "documents/abstract/byteboost_abstract.tex"
)

if ! command -v latexmk >/dev/null 2>&1; then
  echo "check-latex: latexmk not found; a TeX Live install is required." >&2
  exit 2
fi

if [ "$#" -gt 0 ]; then
  roots=("$@")
else
  roots=()
  for r in "${DEFAULT_ROOTS[@]}"; do roots+=("$REPO_ROOT/$r"); done
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# check_one TEX OUTDIR: build TEX from a clean copy in OUTDIR, write the
# verdict to OUTDIR/report.txt, return 0 when clean and 1 otherwise.
check_one() {
  local tex="$1" out="$2"
  local src doc
  src="$(cd "$(dirname "$tex")" && pwd)"
  doc="$(basename "$tex" .tex)"
  mkdir -p "$out/build"

  # Copy ONLY source inputs: never the PDF, never stale aux files. Building
  # from a clean slate is the whole point: the verdict must not depend on any
  # previously compiled artifact.
  shopt -s nullglob
  local f
  for f in "$src"/*.tex "$src"/*.bib "$src"/*.bst "$src"/*.cls "$src"/*.sty; do
    cp "$f" "$out/build"/
  done
  shopt -u nullglob

  cd "$out/build" || return 1

  # Full, converged, from-scratch build. latexmk runs pdflatex + bibtex as
  # many times as needed, so intermediate "rerun / labels may have changed"
  # messages resolve before the final log is inspected. -halt-on-error makes
  # hard errors fail the build immediately; warnings do NOT stop latexmk, so
  # they are parsed for explicitly below.
  # -norc: a user's ~/.latexmkrc (one CI host's sets $out_dir/$aux_dir to
  # build/) would move the log out of reach and every check below would pass
  # vacuously.
  latexmk -norc -pdf -bibtex -interaction=nonstopmode -halt-on-error "$doc.tex" \
    >build.transcript 2>&1
  local build_rc=$?

  local log="$doc.log" blg="$doc.blg" status=0
  {
    if [ "$build_rc" -ne 0 ]; then
      echo "REJECTED ($doc): LaTeX build did not complete cleanly (latexmk exit $build_rc)."
      echo "----- build transcript (last 30 lines) -----"
      tail -n 30 build.transcript
      echo "---------------------------------------------"
      status=1
    fi

    # 0) No log means nothing below can be judged: never pass by default.
    if [ ! -f "$log" ]; then
      echo "REJECTED ($doc): no $log was written, so the build cannot be judged."
      status=1
    fi

    # 1) Hard TeX / LaTeX errors in the final log.
    if [ -f "$log" ] &&
      grep -nE '^!|Emergency stop|Fatal error occurred|LaTeX Error|pdfTeX error' \
        "$log" >errors.txt; then
      echo "REJECTED ($doc): LaTeX errors:"
      sed 's/^/    /' errors.txt
      status=1
    fi

    # 2) LaTeX / font / package / class warnings and over/underfull boxes.
    #    Matches LaTeX's structured warning markers only, so benign package
    #    banners containing the word "warning" are not false positives.
    if [ -f "$log" ] &&
      grep -nE 'LaTeX Warning:|LaTeX Font Warning:|Package [A-Za-z0-9@]+ Warning:|Class [A-Za-z0-9@]+ Warning:|^(Overfull|Underfull) \\[hv]box' \
        "$log" >warnings.txt; then
      echo "REJECTED ($doc): LaTeX warnings:"
      sed 's/^/    /' warnings.txt
      status=1
    fi

    # 3) BibTeX warnings / errors from the .blg. The .blg contains the token
    #    "warning$" in its function-call stats, so match the real markers
    #    only: per-warning "Warning--" lines and the "(There was/were N ...)"
    #    summary.
    if [ -f "$blg" ] &&
      grep -nE 'Warning--|\(There (was|were) [0-9]+ (warning|error)' \
        "$blg" >bibtex.txt; then
      echo "REJECTED ($doc): BibTeX warnings/errors:"
      sed 's/^/    /' bibtex.txt
      status=1
    fi

    if [ "$status" -eq 0 ]; then
      echo "OK: $doc compiled cleanly from scratch with no errors and no warnings."
    fi
  } >"$out/report.txt"
  return "$status"
}

overall=0
pids=()
for i in "${!roots[@]}"; do
  tex="${roots[$i]}"
  if [ ! -f "$tex" ]; then
    echo "REJECTED: $tex: no such LaTeX root."
    overall=1
    continue
  fi
  check_one "$tex" "$WORK/$i" &
  pids[i]=$!
done

for i in "${!pids[@]}"; do
  wait "${pids[$i]}" || overall=1
  cat "$WORK/$i/report.txt"
done
exit "$overall"
