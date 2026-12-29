"""Check the labels in the rendered example page: LaTeX, Word and HTML.

Usage: python3 tests/check_labels.py _site

`tests/check.sh` renders `example.qmd` into `_site` first.
Prints one line per problem and exits 1 when there is any.
"""

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

# The labels `example.qmd` should show, in page order.
# A block with a filename header shows no label in LaTeX, but keeps it in Word.
LATEX_LABELS = [
    "R", "Python", "Julia", "Racket", "Scheme", "Shell", "YAML", "Quarto",
    "R", "R", "Python",
]
WORD_LABELS = LATEX_LABELS + ["R", "R"]

# What each cell of the example's two layout panels should hold.
PANEL_CELLS = ["figure", "figure", "code", "code"]

WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
LATEX_LABEL = re.compile(r"\\noindent\{\\footnotesize\\textsf\{([^}]*)\}\}")


def cell_content(has_figure, has_code):
    """Name what a panel cell holds, for the comparison with PANEL_CELLS."""
    if has_figure:
        return "figure"
    return "code" if has_code else "no figure and no code"


def compare(what, found, expected):
    """Return a problem line when `found` is not `expected`."""
    if found == expected:
        return []
    return [f"{what}: expected {expected}, found {found}"]


def check_latex(tex):
    """Check the labels, their place before the code, and the panel cells."""
    cells = re.findall(r"\\begin\{minipage\}(.*?)\\end\{minipage\}", tex, re.S)
    contents = [
        cell_content("\\includegraphics" in cell, "\\begin{Shaded}" in cell)
        for cell in cells
    ]
    alone = [
        label.group(1)
        for label in LATEX_LABEL.finditer(tex)
        if not re.match(
            r"\\par\\nopagebreak\s*\\begin\{Shaded\}", tex[label.end():]
        )
    ]
    return (
        compare("LaTeX labels", LATEX_LABEL.findall(tex), LATEX_LABELS)
        + compare("LaTeX labels with no code right after", alone, [])
        + compare("LaTeX panel cells", contents, PANEL_CELLS)
    )


def paragraph_style(paragraph):
    """Return a Word paragraph's style name, or an empty string."""
    style = paragraph.find(f"{WORD}pPr/{WORD}pStyle")
    return "" if style is None else style.get(f"{WORD}val")


def check_word(document):
    """Check the labels and the panel cells of a parsed Word document."""
    labels = []
    paragraphs = list(document.iter(f"{WORD}p"))
    for paragraph, following in zip(paragraphs, paragraphs[1:]):
        if paragraph_style(following) == "SourceCode":
            text = "".join(t.text or "" for t in paragraph.iter(f"{WORD}t"))
            if paragraph.find(f"{WORD}r/{WORD}rPr/{WORD}i") is not None:
                labels.append(text)
    contents = []
    for cell in document.iter(f"{WORD}tc"):
        # a figure panel is a table inside the figure's own one-cell table
        if cell.find(f".//{WORD}tc") is not None:
            continue
        styles = [paragraph_style(p) for p in cell.iter(f"{WORD}p")]
        has_figure = cell.find(f".//{WORD}drawing") is not None
        contents.append(cell_content(has_figure, "SourceCode" in styles))
    return (
        compare("Word labels", labels, WORD_LABELS)
        + compare("Word panel cells", contents, PANEL_CELLS)
    )


def check_html(html):
    """Check that the page loads the stylesheet, which writes the labels."""
    if "code-language-labels.css" in html:
        return []
    return ["HTML: the page does not load code-language-labels.css"]


def main(site):
    """Check the three rendered files in `site` and report every problem."""
    tex = (site / "example.tex").read_text(encoding="utf-8")
    html = (site / "example.html").read_text(encoding="utf-8")
    with zipfile.ZipFile(site / "example.docx") as docx:
        document = ElementTree.fromstring(docx.read("word/document.xml"))
    problems = check_latex(tex) + check_word(document) + check_html(html)
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print("All labels are in place in LaTeX, Word and HTML.")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
