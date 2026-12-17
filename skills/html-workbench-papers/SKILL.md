---
name: html-workbench-papers
description: Build a single self-contained, offline HTML workbench that compares results reported in published papers (values transcribed from their tables and figures), with SVG charts and on-page controls. Use when asked to compare paper results, literature estimates or published model outputs side by side in an interactive HTML page. For model scenario runs against a reference dataset, use html-workbench-scenarios instead.
---

# HTML workbench for papers

Results from several publications side by side. Read the `html-workbench` skill first:
it holds the shared pattern. This skill only lists what is specific to papers.


## Data

- **One long table** with one row per reported value: `source` (a short citation key,
  e.g. `Smith2021`), variable, region or stratum, year or period, value and unit.
- **Provenance** on every row: the table or figure number and the page in the paper.
  Mark values read off a figure as approximate.
- **Units**: harmonise them before plotting and note every conversion. Keep the value
  and unit as reported in the table view.
- **Bibliography table**: citation key, full reference, DOI link and a one-line note on
  the method or scope of each paper.


## Page

- The metadata block shows the bibliography table.
- One section per variable compared, with a caveat on differences in definitions, scope
  or system boundaries between papers.
- One checkbox per paper to show or hide its values.


## Comparison

- **No reference by default.** All papers are peers. A reference (one paper, an
  inventory, or own model results) is optional and drawn first when present.
- **Do not interpolate.** Papers report single years or periods: draw points, or bars
  spanning the period, rather than lines through missing years.
