# Figurestead documentation

Start with **Python 0.9.0a9** and **browser 0.9.0-alpha.9**.
Use exact versions. The npm `alpha` tag selects alpha.9 and `latest` selects alpha.1.

## Reading and checking figures

- [Trace observations at exactly coincident points](scatter-membership.md)
- [Compare unequal samples on common bins](histogram-medians.md#compare-datasets-of-different-sizes)
- [Choose a center for a diverging matrix](diverging-matrix.md)
- [Recover from a clipped heading or label](python-layout-and-comparison.md#title-and-focus-bounds)
- [Keep browser lines separate across missing observations](line-series-semantics.md#browser-line-gaps)
- [Keep UTC instants distinct](browser-axis-ticks.md)

## Make a figure

- [Install and make your first figure](getting-started.md)
- [A labeled Python line with PNG and SVG output](../examples/python-labeled-line.py)
- [Python plotting reference and version history](python-plotting.md) (`series_slots`, `point_style`, `series_styles`, `draw_order`, `legend_order`, `shared_bins`, `stat="fraction"`, and `ecdf()` are in published Python 0.9.0a8 and absent from published 0.9.0a7; there is no browser empirical CDF)
- [Choose among the six themes](theme-selection.md)
- [Complete browser consumer example](../web/README.md#first-figure)
- [Compare ordinary legends and direct labels](../examples/direct-series-labels/README.md)
- [Inspect the retained a4/alpha.5 gallery](../examples/published-gallery/README.md)

## Behavior and limits

- [Line identity, rhythm, marker cadence and missing values](line-series-semantics.md)
- [Direct-label placement and fallback](direct-series-labels.md)
- [Sequential heatmaps](sequential-heatmaps.md)
- [Histogram median ownership](histogram-medians.md)
- [Categorical-matrix domains](categorical-matrix-domains.md)
- [Browser SVG typography](svg-export-typography.md)

## Evidence and release records

- [Reference themes and their bounded qualification](reference-themes.md)
- [Static palette versus rendered-series contrast](rendered-series-contrast.md)
- [Release records](../release/README.md)
- [Historical Evidence Atlas](https://charlesmish.github.io/figurestead/evidence/)
- [Historical specimen study and design records](../specimen-study/README.md)

Historical examples and release inventories keep their original versions. The controls
above introduced in Python 0.9.0a8 remain available in 0.9.0a9.
There is no browser empirical CDF. See [published releases and source work](getting-started.md#published-release-versus-source-work).
