# Which rows share a scatter point?

A ring marks one location. Several observations from the same or different series
can occupy that location. Use `scatter_membership` to keep a companion table of
all the source rows, including singletons, without moving the plotted points.
The helper is opt-in. An ordinary `scatter` call still returns `(figure, axes)`.

## From observations to a table

```python
import json
from figurestead import scatter_membership, validate_scatter_membership

x = [2.4, 4.0, 2.4]
y = [7, 11, 7]
ids = ["S04", "N07", "N09"]
stations = ["South", "North", "North"]
table = scatter_membership(x, y, row_ids=ids, series=stations)
saved = json.dumps(table, allow_nan=False)
validate_scatter_membership(json.loads(saved), x, y, row_ids=ids, series=stations)
```

The first entry identifies two readings at exactly the same coordinates.

```json
{
  "x": 2.4,
  "y": 7.0,
  "count": 2,
  "members": [
    {"index": 0, "row_id": "S04", "series": "South"},
    {"index": 2, "row_id": "N09", "series": "North"}
  ]
}
```

Supply nonempty, equal-length lists, tuples or one-dimensional NumPy arrays.
Use unique, stable text IDs and optional text series keys. Omit `series` for
anonymous observations, recorded as JSON `null`. Text must be nonblank and
free of NUL characters. Use shareable IDs if distributing the table.

Coordinates must be finite real numbers that convert exactly to binary64.
The helper checks original scalars before grouping. For instance, it rejects
an input integer of `2**53 + 1` that would round onto `2**53`. A conversion
that happened before the call cannot be undone. Positive and negative zero
share a location. Nearby points that touch at one display size remain distinct.
Handle missing rows explicitly before forming the scatter and report exclusions
alongside the figure.

Locations appear in first-occurrence order. Each member's zero-based `index`
refers to its position in the supplied columns. If rows are filtered or sorted,
carry their IDs with them and rebuild the table for that input order.

## Identify ties and check the export

```python
from figurestead import FocusAnnotation, scatter

ties = [(p["x"], p["y"]) for p in table if p["count"] > 1]
focus = (FocusAnnotation(observations=ties, label="Shared coordinates",
                         label_position=(3.9, 8.5)) if ties else None)
fig, ax = scatter(x, y, series=stations, focus=focus)
```

The author chooses the caption position. Passing the coordinates as a focus
list keeps one ring per shared location. A table travels separately from the
PNG or SVG. Review the exported image at its intended size to check the rings
and text.

Validate a saved table against the independent source columns. The check
returns `None` on success and raises `ValueError` on a mismatch, including
a changed field, source index, location or member order. Swapping two IDs
between locations in the same series preserves the counts, the ID set and
the image. Checking the complete membership still catches that swap.
Validation cannot detect a mistake shared by the table and the reference
input, or establish which data a separate image used.

Run [the complete example](../examples/python-scatter-membership.py)
against an installed build to save and check the JSON table and draw PNG
and SVG versions of a ten-reading comparison.

```sh
python examples/python-scatter-membership.py --output-dir ./figures
```
