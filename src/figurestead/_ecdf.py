"""Marker-free orthogonal strokes for the empirical CDF.

Ordinary Matplotlib simplification can replace a dense staircase with diagonal
chords once the steps fall inside the pixel threshold. These artists keep the
authored horizontal and vertical segments and turn that simplification off for
the path that is actually drawn, including SVG export. Matplotlib 3.7 is the
dependency floor; nothing here calls ``Axes.ecdf``.
"""

import numpy as np
from matplotlib.legend_handler import HandlerBase
from matplotlib.lines import Line2D

_INEXACT = "must convert exactly to a finite binary64 plotting coordinate"


def exact_binary64(value):
    """Return ``value`` as float64, or raise if that coordinate is not exact.

    Integers wider than the 53-bit significand, such as ``2**53 + 1``, must
    not be rounded onto a neighboring observation. Floats that are already
    binary64, and integers that convert back to themselves, stay admitted.
    The check reads the original scalar: casting a mixed list to one array
    first can hide the lost integer.
    """
    if isinstance(value, np.ndarray):
        if value.shape != ():
            raise ValueError(_INEXACT)
        value = value[()]
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ValueError(_INEXACT)
    try:
        coordinate = np.float64(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(_INEXACT) from exc
    if not np.isfinite(coordinate):
        raise ValueError(_INEXACT)
    if isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_)):
        if int(coordinate) != int(value):
            raise ValueError(_INEXACT)
    elif isinstance(value, np.floating) and type(value)(coordinate) != value:
        raise ValueError(_INEXACT)
    return coordinate


def _is_original_scalar(value):
    """True for one number, not for a row.

    A row may be a list, an array, or another array-like such as a Series.
    Those stay rows. A mixed Python list of numbers is still a list of
    scalars, so each original value can be checked before the list is coerced.
    """
    if isinstance(value, (str, bytes, bytearray, list, tuple, range)):
        return False
    if isinstance(value, np.ndarray):
        return value.shape == ()
    return isinstance(value, (bool, int, float, np.bool_, np.integer, np.floating))


def _reject_inexact(scalar, item_path):
    try:
        exact_binary64(scalar)
    except ValueError as exc:
        raise ValueError(f"{item_path}: {exc}") from exc


def _reject_row(row, item_path):
    for index, scalar in np.ndenumerate(np.asarray(row)):
        suffix = "".join(f"[{i}]" for i in index)
        _reject_inexact(scalar, f"{item_path}{suffix}")


def require_exact_binary64_inputs(values, datasets, *, path="ecdf.values"):
    """Reject observations that are not exact finite binary64 coordinates.

    Row boundaries come from distribution admission. A Python list or tuple,
    whether it is the whole call or one nested row, is checked from its
    original scalars before the converted row is used. Mixing ``float(2**53)``
    with ``2**53 + 1`` otherwise rounds the integer before this check. An
    array-like row, including a Series, keeps the admitted array so its
    original integer dtype is still visible.
    """
    if isinstance(values, (list, tuple)) and values and all(_is_original_scalar(item) for item in values):
        for index, scalar in enumerate(values):
            _reject_inexact(scalar, f"{path}[{index}]")
        return
    if len(datasets) == 1 and not isinstance(values, (list, tuple)):
        _reject_row(datasets[0], path)
        return
    for index, row in enumerate(datasets):
        original = values[index] if isinstance(values, (list, tuple)) else None
        if isinstance(original, (list, tuple)):
            for offset, scalar in enumerate(original):
                _reject_inexact(scalar, f"{path}[{index}][{offset}]")
        else:
            _reject_row(row, f"{path}[{index}]")


def exact_coordinate_array(data):
    """One-dimensional float64 copy, converted one original scalar at a time."""
    array = np.asarray(data)
    flat = array.reshape(-1) if array.ndim != 1 else array
    return np.array([exact_binary64(item) for item in flat], dtype=np.float64)


def ecdf_vertices(data, left, right):
    """Orthogonal right-continuous vertices and this dataset's own jumps.

    ``F(x)`` is the number of observations at or below ``x`` divided by the
    full sample size. Ties share one jump. ``left`` and ``right`` are pooled
    observed endpoints: a strictly wider span adds a zero plateau on the left
    and a one plateau on the right. Endpoints that already belong to this
    dataset add no extra observed value. Each plotted x is an exact finite
    binary64 coordinate; inexact integers are rejected rather than rounded
    onto the same jump.
    """
    observed = exact_coordinate_array(data)
    unique, counts = np.unique(observed, return_counts=True)
    heights = np.cumsum(counts, dtype=np.float64) / np.float64(observed.size)
    xs = []
    ys = []
    first = float(unique[0])
    if left < first:
        xs.append(float(left))
        ys.append(0.0)
    xs.append(first)
    ys.append(0.0)
    for index, (x_value, height) in enumerate(zip(unique, heights)):
        x_value = float(x_value)
        height = float(height)
        xs.append(x_value)
        ys.append(height)
        if index + 1 < len(unique):
            xs.append(float(unique[index + 1]))
            ys.append(height)
        elif right > x_value:
            xs.append(float(right))
            ys.append(height)
    return np.column_stack((xs, ys)), unique, heights


class EcdfStep(Line2D):
    """Draw the supplied orthogonal vertices without markers or simplification."""

    def __init__(self, x, y, **kwargs):
        super().__init__(x, y, **kwargs)
        self.set_drawstyle("default")
        self.set_marker("None")
        self.set_solid_capstyle("butt")
        self.set_dash_capstyle("butt")
        self.set_solid_joinstyle("miter")
        self.set_dash_joinstyle("miter")

    def recache(self, always=False):
        super().recache(always=always)
        self._keep_orthogonal_path(self._path)

    def _transform_path(self, subslice=None):
        super()._transform_path(subslice)
        # Subsampling outside the view builds a new Path. Disable simplification
        # on that object before the draw transform copies the flag into SVG.
        self._keep_orthogonal_path(self._transformed_path._path)

    @staticmethod
    def _keep_orthogonal_path(path):
        if path is not None:
            path.should_simplify = False


class EcdfStepLegend(HandlerBase):
    """A marker-free step sample using the body's color, width, and rhythm."""

    def create_artists(self, legend, orig, xdescent, ydescent, width, height, fontsize, trans):
        x0 = -xdescent
        y0 = -ydescent
        vertices = np.array([
            [x0, y0 + 0.22 * height],
            [x0 + 0.34 * width, y0 + 0.22 * height],
            [x0 + 0.34 * width, y0 + 0.55 * height],
            [x0 + 0.67 * width, y0 + 0.55 * height],
            [x0 + 0.67 * width, y0 + 0.88 * height],
            [x0 + width, y0 + 0.88 * height],
        ])
        sample = EcdfStep(vertices[:, 0], vertices[:, 1])
        sample.update_from(orig)
        sample.set_marker("None")
        sample.set_drawstyle("default")
        sample.set_transform(trans)
        sample.set_clip_on(False)
        return [sample]
