#!/usr/bin/env bash
# Render the example page in every format, then check the labels.
# Needs Quarto with TinyTeX, R with the rmarkdown package, and Python 3.
# Run it from the repository root: bash tests/check.sh
set -euo pipefail

for format in html docx revealjs pdf; do
  echo "Rendering example.qmd to ${format}"
  quarto render example.qmd --to "${format}"
done
quarto render example.qmd --to latex --output example.tex

# Rendering one format can remove another's page from _site,
# so check that all of them are there before reading them.
for page in example.html example.docx example-slides.html example.pdf example.tex; do
  if [ ! -s "_site/${page}" ]; then
    echo "_site/${page} is missing or empty"
    exit 1
  fi
done

python3 tests/check_labels.py _site
