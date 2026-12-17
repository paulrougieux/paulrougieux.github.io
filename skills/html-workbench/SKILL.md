---
name: html-workbench
description: Base pattern for a single self-contained, offline HTML workbench that compares two or more datasets with SVG charts driven by sliders, toggles and checkboxes. Use when asked to create, extend or restyle an interactive HTML comparison page. Read the specialised skill as well when it applies: html-workbench-scenarios for model scenario runs against a reference, html-workbench-papers for results reported in published papers.
---

# HTML workbench

A one-file interactive page that compares two or more datasets through time, variables
and units. No server, no CDN, no network: the file can be emailed or opened from disk.

This skill holds what every workbench shares. Read the specialised skill as well when it
applies:

- `html-workbench-scenarios`: model scenario runs compared with a reference dataset.
- `html-workbench-papers`: results transcribed from published papers.


## Components

Reuse the project's existing components before writing new ones. All pages of a project
share them:

- **Page shell**: one HTML template with the top bar, the metadata block and an empty
  host for the sections.
- **Stylesheet**: the colour tokens for light and dark. Add page-specific rules, never a
  new palette.
- **Shared script**: payload loading, SVG drawing helpers, axes, tooltip, legend,
  controls and section mounting. Any helper a second page needs goes here. Draw plain
  SVG: a plotting library would be larger than the data.
- **Section modules**: one file per standard section, registered with `figure({id, num,
  nav, title, lede, caveat, state, controls, render})`. Each takes an adapter (`num`,
  `sources()`, `rows()`), so pages with different data can register the same section.
- **Page writer**, in any language: inlines the payload, styles and scripts into one
  HTML file. The payload holds the tables and a `meta` block (years, labels, source
  names), for example as JSON, gzipped and base64-encoded.


## Page layout

1. **Top bar**, sticky, wrapping onto several lines on narrow screens:
   - the page title on the left;
   - one numbered link per section in the middle, built from the registered sections so
     that adding a section adds its link;
   - a theme button on the right that cycles system, light and dark. The choice is
     kept in `localStorage` and every chart is redrawn in the theme's colours.
2. **Metadata block** that describes the data sources. Its content depends on the kind
   of sources (see the specialised skills).
3. **Sections**, in a fixed order shared by all pages of a project, then page-specific
   extras. Skip a section the page has no data for.


## Sections

A section is one numbered block that answers one question, about one page in size: a
single plot, or a collection of panels when the plot is faceted. From top to bottom:

- a number and title;
- a lede: what is compared, and what each control does. A lede is the short introductory
  paragraph under the title (a newspaper term for the opening lines of a story);
- optionally a caveat on known differences in definitions between sources;
- a control row: sliders, button rows for mutually exclusive choices, select lists,
  checkboxes;
- the legend and the chart with a hover tooltip and crosshair, or a table when the
  content is tabular;
- a footer with "Show table" (the data behind the chart) and "Download SVG".

A section may hold several views of the same subject behind a "View" switch. A closely
related follow-up can be a sub-section, numbered "3b", without a link in the top bar.

Each section keeps its own `state`. Controls change it, then call `redraw` (chart only)
or `rerender` (controls and chart). Sliders call `redraw`, so that the slider is not
rebuilt under the pointer while dragging.


## Data

- **Long format with a `source` column** in every table. The page loops over sources, so
  adding a source is adding rows, not code.
- **Colours** come from a bounded categorical palette, in a stable order. This sets the
  maximum number of sources.
- **Align before comparing**: match units and period definitions between sources.
- **Missing data**: show "No data for this selection", never a misleading zero.


## Final checks

1. Check the size of the HTML file.
2. Open it from disk in both themes and drag each slider end to end.
3. Check that every source appears in the legend and in the table view.
