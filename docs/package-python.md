# Figurestead

Experimental scientific figures for Python: line, scatter, histogram,
strip-summary, heatmap, and empirical CDF figures with explicit labels and themes.

## Python 0.9.0a8

Requires Python >=3.10, Matplotlib >=3.7, NumPy >=1.24 and Pillow >=10.
Preparation candidate: the command below is for this version after publication.
For the currently published release, use Python 0.9.0a7. The published browser
package remains `@figurestead/web@0.9.0-alpha.8`; this candidate does not
replace it. To review now, install the exact retained candidate wheel or sdist.
In a fresh virtual environment:

```sh
python -m pip install figurestead==0.9.0a8
```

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

Published in a7: Figurestead-authored legend labels that begin with an
underscore, including literal `_nolegend_`, stay eligible for ordinary legends
and direct-label fallback. Caller-owned Matplotlib artists keep Matplotlib's
own underscore rules. Ordinary `heatmap()` turns profile gridlines off after
axis styling so those lines do not cross cell centers. `line()` still draws its
profile grid. Those repairs do not add observations, a new scale, or a browser heatmap.

New in this unpublished candidate, and absent from published 0.9.0a7:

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

The [plotting reference](python-plotting.md) and
[candidate notes](../release/notes/0.9.0a8.md) in this source distribution
state the contracts and the limits. Published 0.9.0a7 remains five plotters.

Inspect exports at their intended size. Shared Python/browser semantics do not
imply identical pixels or matching renderer coverage. Reference themes have a
bounded three-series line designation, not universal accessibility or physical
print qualification.

[Line behavior and limits](https://github.com/CharlesMish/figurestead/blob/41ba0793d8d8c07ecb00dee9fa1c075cff596a55/docs/line-series-semantics.md)
· [Source](https://github.com/CharlesMish/figurestead)
· [Issue tracker](https://github.com/CharlesMish/figurestead/issues)

MIT licensed.
