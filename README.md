# code-language-labels

A [Quarto](https://quarto.org/) extension that labels each highlighted code
block with the name of its language ("R", "Python", "Julia", "Shell", ...),
in every output format.

In HTML and revealjs it is plain CSS keyed on the class Pandoc already puts
on every highlighted block (`<pre class="sourceCode r">`), attached by a short
filter, and nothing is written into the page per block.
In PDF, Word, EPUB and the other formats, where the stylesheet does not
apply, the filter writes the label as a small line above each block.
That path labels any block whose class is in its map, while the CSS needs the
`sourceCode` class Pandoc adds only to languages it can highlight,
so a language Pandoc cannot highlight can get a label in PDF but not in HTML.
In PDF it uses the `needspace` LaTeX package to start a new page when fewer
than six lines are left, so a label is not left alone at a page's foot above
a short block; a block whose first lines are unusually tall could still split
from its label.
Tested with Quarto 1.11.9.
It labels executed chunks and plain fences alike, and never labels chunk
output, which carries no language class.

## Installation

```bash
quarto add d-morrison/code-language-labels
```

If you vendor the extension by copying files instead, copy the whole
`_extensions/code-language-labels/` directory, including its `LICENSE`.

## Usage

Add it to `_quarto.yml` to label every page in a project:

```yaml
filters:
  - d-morrison/code-language-labels
```

or to one document's front matter.

- **Opt a block out** with the class `no-language-label`:
  ```` ```{.python .no-language-label} ```` for a plain fence,
  or `#| class-source: no-language-label` in an executed chunk.
- **A block with a `filename`** keeps Quarto's own filename header and gets no
  second label, in the formats that print that header
  (HTML, revealjs, PDF, EPUB and Markdown).
  Word and Typst print no filename header, so there the block keeps its
  language label.
  Use `filename` when a block needs a custom title.
- **A language missing from the map** gets no label.
  To cover it, add a line to both maps:
  the CSS rules in `_extensions/code-language-labels/code-language-labels.css`
  (HTML formats) and the `LABELS` table in
  `_extensions/code-language-labels/code-language-labels.lua` (other formats).

## Why not `andrewheiss/language-name`?

That extension does the same job with a Lua filter that writes a `<style>`
element per block and capitalizes the class name for the label ("Sh", "Yaml").
It also labels nothing unless `language-name: show-all: true` is set.
This one needs no options and gives each language its conventional spelling.

## License

MIT
