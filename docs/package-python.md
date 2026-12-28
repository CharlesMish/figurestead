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

[Source](https://github.com/CharlesMish/figurestead)
· [Issue tracker](https://github.com/CharlesMish/figurestead/issues)

MIT licensed.
