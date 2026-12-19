-- Label each highlighted code block with its language.
--
-- In HTML formats (html, revealjs) all the work is done in CSS, keyed on the
-- language class Pandoc puts on <pre class="sourceCode LANG">; this filter
-- only attaches the stylesheet.
--
-- In every other format (PDF, docx, typst, ...) no stylesheet applies, so the
-- filter writes the label as a small line directly above each code block.
-- Keep LABELS in step with the content rules in code-language-labels.css.
-- Output blocks carry no language class and stay unlabeled.

local LABELS = {
  r = "R",
  python = "Python",
  julia = "Julia",
  stan = "Stan",
  sql = "SQL",
  sh = "Shell",
  bash = "Shell",
  zsh = "Shell",
  powershell = "PowerShell",
  yaml = "YAML",
  json = "JSON",
  toml = "TOML",
  markdown = "Markdown",
  md = "Markdown",
  qmd = "Quarto",
  quarto = "Quarto",
  latex = "LaTeX",
  tex = "LaTeX",
  html = "HTML",
  css = "CSS",
  scss = "SCSS",
  javascript = "JavaScript",
  js = "JavaScript",
  ojs = "Observable JS",
  typescript = "TypeScript",
  lua = "Lua",
  c = "C",
  cpp = "C++",
  java = "Java",
  rust = "Rust",
  go = "Go",
  matlab = "MATLAB",
  sas = "SAS",
  stata = "Stata",
  dockerfile = "Dockerfile",
  diff = "Diff",
}

-- The label for a code block, or nil when it gets none: no known language,
-- the opt-out class, or a `filename` header, as in the CSS.
local function label_for(block)
  if block.attributes["filename"] ~= nil then
    return nil
  end
  local name = nil
  for _, class in ipairs(block.classes) do
    if class == "no-language-label" then
      return nil
    end
    if name == nil then
      name = LABELS[class]
    end
  end
  return name
end

local function latex_label(name)
  -- \needspace starts a new page unless the label and the block's first
  -- lines fit on this one, so a label never sits alone at a page's foot;
  -- \nopagebreak alone does not stop a break before a verbatim block.
  quarto.doc.use_latex_package("needspace")
  return pandoc.RawBlock(
    "latex",
    "\\needspace{6\\baselineskip}"
      .. "\\noindent{\\footnotesize\\textsf{" .. name .. "}}\\par\\nopagebreak"
  )
end

local function label_blocks(block)
  local name = label_for(block)
  if name == nil then
    return nil
  end
  if quarto.doc.is_format("latex") then
    return { latex_label(name), block }
  end
  return { pandoc.Plain({ pandoc.Emph({ pandoc.Str(name) }) }), block }
end

if quarto.doc.is_format("html") then
  return {
    {
      Pandoc = function(doc)
        quarto.doc.add_html_dependency({
          name = "code-language-labels",
          version = "1.1.0",
          stylesheets = { "code-language-labels.css" }
        })
        return doc
      end
    }
  }
end

return {
  { CodeBlock = label_blocks }
}
