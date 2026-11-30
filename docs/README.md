# Figurestead documentation

Start with the published **Python 0.9.0a6 / browser 0.9.0-alpha.7** packages.
The Python and browser counters are independent; npm `latest` remains alpha.1.

## Make a figure

- [Install and make your first figure](getting-started.md)
- [A labeled Python line with PNG and SVG output](../examples/python-labeled-line.py)
- [Python: PlotSpec and plotters](python-plotting.md) (`ecdf` is unreleased and available from candidate source; it is not in published Python 0.9.0a6 and not in the retained 0.9.0a7 wheel)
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

Historical images and manifests retain their original versions. PRs #60, #62 and #63 are included in the published a6/alpha.7 artifacts; the producing/retaining records remain historical. Follow the [release/source distinction](getting-started.md#published-release-versus-source-work).
