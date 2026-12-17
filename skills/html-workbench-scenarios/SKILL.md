---
name: html-workbench-scenarios
description: Build a single self-contained, offline HTML workbench that compares a reference dataset with one or more model scenario runs, using small-multiple SVG charts driven by sliders, toggles and checkboxes. Use when asked to create, extend or restyle an interactive HTML report, a scenario comparison page, or a "model vs reference" workbench. For comparing results reported in published papers, use html-workbench-papers instead.
---

# HTML workbench for scenarios

Model scenario runs compared with a reference dataset. Read the `html-workbench` skill
first: it holds the shared pattern. This skill only lists what is specific to scenarios.


## Data

- **Reference and runs**: one source is the reference, drawn first with a fixed colour.
  The runs take the next colours of the palette.
- **Common keys**: restrict to the years and strata present in every source.
- **External sources** are separate small tables drawn as extra lines, each behind its
  own checkbox.
- **Section adapters** may expose `runs()` instead of `sources()` when the reference is
  handled apart.


## Page

- **Top bar**: a short tag that names the reference dataset, before the page title.
- **Metadata block**:
  - the names of the input configuration files;
  - the configuration as a table hidden by default, with one column per run and
    differing values in bold;
  - a short explanation of the reference data.
- **Page writer**: typically called from the code that runs the model, so that the page
  can be rebuilt after each run.


## Comparison forms

- Side-by-side bars, one bar per source in each category.
- Lines through time, one per source, with the gap to the reference shaded.
- Ratio scatter: run / reference for one variable on x, another on y.
- Summary tables: totals per source, indicators.
