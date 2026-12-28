# Figurestead documentation

Start with the published **Python 0.9.0a8 / browser 0.9.0-alpha.8** packages.
Python 0.9.0a8 is the current Python install. The browser package remains alpha.8.
The Python and browser counters are independent; npm `alpha` is alpha.8 and `latest` remains alpha.1.
There is no browser empirical CDF.

## Source studies after a8

- [Trace observations at exactly coincident points](scatter-membership.md)
- [Compare unequal samples on common bins](histogram-medians.md#compare-datasets-of-different-sizes) using the existing a8 fraction mode
- [Choose a center for a diverging matrix](diverging-matrix.md)
- [Keep UTC instants distinct](browser-axis-ticks.md)

## Make a figure

- [Install and make your first figure](getting-started.md)
- [A labeled Python line with PNG and SVG output](../examples/python-labeled-line.py)
- [Python: PlotSpec, plotters, and the published 0.9.0a8 controls](python-plotting.md) (`series_slots`, `point_style`, `series_styles`, `draw_order`, `legend_order`, `shared_bins`, `stat="fraction"`, and `ecdf()` are in published Python 0.9.0a8 and absent from published 0.9.0a7; there is no browser empirical CDF)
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

Historical images and manifests retain their original versions. PRs #67 and #69 are in the published browser alpha.8 artifact. PRs #68 and #70 are in published Python 0.9.0a7. PRs #73 through #78 are in published Python 0.9.0a8 and absent from published 0.9.0a7. There is no browser empirical CDF. The retained browser tarball and the a7 archives were not produced by 0.9.0a8. Producing and retaining records remain historical. Follow the [release/source distinction](getting-started.md#published-release-versus-source-work).
