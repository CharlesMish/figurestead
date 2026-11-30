# Figurestead documentation

Start with the published **Python 0.9.0a7 / browser 0.9.0-alpha.8** packages.
Python 0.9.0a8 is an unpublished candidate and is not that install.
The Python and browser counters are independent; npm `alpha` is alpha.8 and `latest` remains alpha.1.

## Make a figure

- [Install and make your first figure](getting-started.md)
- [A labeled Python line with PNG and SVG output](../examples/python-labeled-line.py)
- [Python: PlotSpec, published plotters, and the unpublished a8 controls](python-plotting.md) (`ecdf` and the new authoring controls are the unpublished 0.9.0a8 candidate; they are not in published 0.9.0a7)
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

Historical images and manifests retain their original versions. PRs #67, #68, #69 and #70 are included in the published a7/alpha.8 artifacts. PRs #73 through #78 are in the unpublished Python 0.9.0a8 candidate, not in the published package. Producing and retaining records remain historical. Follow the [release/source distinction](getting-started.md#published-release-versus-source-work).
