# Signed values in Python categorical matrices

For a departure from a reference, choose the center in the original units.
Zero is natural for forecast errors or annual mass change. A ratio might
instead use 1. The caller chooses that reference and both limits explicitly.

```python
from figurestead import PlotSpec, save_figure
from figurestead.extensions.matrix import categorical_matrix

data = {
    "xCategories": ["A", "B", "C", "D", "E"],
    "yCategories": ["Noon"],
    "valueScale": {"domain": [-2, 4], "label": "Forecast minus observation (°C)"},
    "cells": [
        {"x": "A", "y": "Noon", "value": -1, "label": "-1"},
        {"x": "B", "y": "Noon", "value": 0, "label": "0"},
        {"x": "C", "y": "Noon", "value": 2, "label": "+2"},
        {"x": "D", "y": "Noon", "status": "missing", "value": None},
        {"x": "E", "y": "Noon", "status": "insufficient", "value": None},
    ],
}
fig, ax = categorical_matrix(
    data, diverging_center=0, spec=PlotSpec(title="Forecast error by station")
)
save_figure(fig, "noon.svg")
```

## Reading the scale

- The low bound maps to clay, the center to a light neutral and the high bound
  to deep teal. The colorbar labels those three values in the declared units.
  The palette has the same orientation in light and dark themes.
- Each side is linear and occupies half the bar. With limits of −2 and +4,
  the values −1 and +2 are each halfway along their side. To compare magnitudes
  across signs, use limits equally distant from the center.
- Reuse the same domain, center and units across panels. A constant or entirely
  positive sample retains the full declared scale. Values outside the domain
  raise an error. Figurestead never infers a center from the sample.
- Numeric zero stays in the image array. Missing cells, including omitted
  coordinates, are masked and outlined. Insufficient cells are masked and
  hatched. Each present status has a legend entry.
- A finite palette can give very close values the same color. Include short
  cell labels such as signs or actual values when a small difference matters.
  Check the export at reading size. The caller supplies label text, source
  identities, statistical rules and any uncertainty overlays.

## Scope and inspection

`diverging_center` is a Python rendering keyword introduced for 0.9.0a9.
Omitting it or passing `None` preserves the established theme ramp. Record the
keyword with the plotting script when sharing data. The cross-runtime
`valueScale` object alone does not request this treatment. Python
`heatmap()` and the browser renderer are unchanged.

The center must be a finite real number strictly between the domain endpoints.
Both distances to the center must be finite. Supply original data to the
renderer. The diverging option checks that endpoints, center and observed
values convert exactly to binary64 before axes creation or modification.
For example, converting `2**53 + 1` would move it onto `2**53` and is rejected.
Precision lost during earlier conversion or normalization cannot be recovered.

Inspect `ax.images[0].get_array()` and `ax.images[0].get_clim()` for the original
values, mask and domain. The image norm maps low, center and high to 0, 0.5
and 1. The colorbar uses these unit display positions to avoid rounding its
gradient through very narrow or very large data intervals. Its three printed
ticks retain the exact scale values, including a fractional center with
`format="integer"`. The percent format multiplies each value by 100 for display.

Run `python examples/python-diverging-matrix.py --output-dir ./figures` for a
complete synthetic example with PNG and SVG exports.
