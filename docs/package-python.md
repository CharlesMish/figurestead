# Figurestead

Experimental scientific figures for Python: line, scatter, histogram,
strip-summary, heatmap, and empirical CDF figures with explicit labels and themes.

## Python 0.9.0a9

This version adds traceable scatter memberships, shared focus rings,
export bounds checks for titles and focus labels, and an optional diverging
scale for the categorical matrix extension. It requires Python >=3.10,
Matplotlib >=3.7, NumPy >=1.24 and Pillow >=10.

For review, install the supplied wheel in a fresh environment. Once this
exact version is available on PyPI, install with
`python -m pip install figurestead==0.9.0a9`. The browser package has an
independent version and release process.

```python
from figurestead import PlotSpec, line, save_figure

figure, axes = line(
    [0, 1, 2], [[0, 1, 0]],
    theme="lavender_fog_notebook",
    spec=PlotSpec(title="Synthetic response", xlabel="Time (s)",
                  ylabel="Response (a.u.)", note="Synthetic example; not measurements."),
)
save_figure(figure, "response.png", dpi=150)
save_figure(figure, "response.svg")
```

The destination directory must exist. `save_figure` stages and replaces a single
output file only after a successful save. Rendering errors propagate and leave
an existing destination unchanged. For streams or intentionally external SVG
images, use Matplotlib's `figure.savefig` and manage those outputs directly.

## Keeping the data inspectable

- Use `scatter_membership(x, y, row_ids=ids, series=groups)` for an ordered
  table of exact plotted locations and original rows. Round-trip it through
  JSON and check it with `validate_scatter_membership(table, x, y, row_ids=ids,
  series=groups)` against the trusted inputs. A ring can highlight one or
  more selected locations with a shared label. A ring alone carries no count.
- Supply ordered metadata. Sets and frozensets are rejected for positional
  labels and assignments. If a title or focus label exceeds the page, adjust
  the figure or text placement and export again.
- In `figurestead.extensions.matrix.categorical_matrix`, opt into a diverging
  palette with `diverging_center=0` and a domain spanning zero. The original
  values stay in the image. Include a unit label. An observed zero, a missing
  cell and an insufficient sample have distinct meanings.
- To compare unequal samples across histogram panels, supply identical bin
  edges, matched axis limits and `stat="fraction"`. Each denominator includes
  observations that fall outside the displayed bins.

The source distribution includes the plotting reference and runnable examples
in `examples/`. Inspect each export at its intended reading size.

## Earlier Python releases

Published in a7: Figurestead-authored legend labels that begin with an
underscore, including literal `_nolegend_`, stay eligible for ordinary legends
and direct-label fallback. Caller-owned Matplotlib artists keep Matplotlib's
own underscore rules. Ordinary `heatmap()` turns profile gridlines off after
axis styling so those lines do not cross cell centers. `line()` still draws its
profile grid. Those repairs do not add observations, a new scale, or a browser heatmap.

### New in published 0.9.0a8, and absent from published 0.9.0a7

- `scatter` and `strip_summary` accept optional `series_slots` for persistent
  point-series color and glyph identity. Omitting the map keeps the previous marks.
- Optional `point_style` and `series_styles` set marker size, opacity, and
  glyph without moving coordinates or changing which rows are drawn.
- Optional `draw_order` and `legend_order` set painting order and legend
  reading order independently. Omitting either leaves that order unchanged.
- Histogram `shared_bins=False` remains the default. `shared_bins=True` uses
  one pooled scalar binning for every dataset. Explicit edges are unchanged.
- Histogram `stat="count"` remains the default. `stat="fraction"` divides each
  bin count by the full sample size. It is not a density and not an empirical CDF.
- `ecdf()` draws a right-continuous empirical CDF. Each dataset is divided by
  its own sample size. The stroke is a marker-free orthogonal step.
  `render("ecdf", values=...)` calls the same plotter.

There is no browser empirical CDF. The browser and Python renderers have
different coverage. Check the documentation for the installed version.

[Source](https://github.com/CharlesMish/figurestead)
· [Issue tracker](https://github.com/CharlesMish/figurestead/issues)

MIT licensed.
