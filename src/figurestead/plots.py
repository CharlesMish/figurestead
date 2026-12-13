"""Reusable chart renderers built from figurestead primitives."""

from __future__ import annotations

from collections.abc import Sequence, Mapping
from dataclasses import replace
from itertools import count
import warnings

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patheffects as pe
from matplotlib.transforms import ScaledTranslation

from .core import (
    PlotSpec,
    add_note,
    draw_points,
    draw_summary_line,
    ensure_axes,
    resolve,
    series_colors,
    style_axes,
    style_legend,
)
from ._sequential import sequential_colormap
from ._ecdf import (
    EcdfStep,
    EcdfStepLegend,
    ecdf_vertices,
    exact_coordinate_array,
    require_exact_binary64_inputs,
)
from ._histogram_legend import histogram_legend
from ._legend import authored_label, legend_entries
from ._line_identity import IdentityLine, IdentityLegend, LINE_IDENTITIES, line_marker_indices
from .presentation import (
    FocusAnnotation, _real_coordinate, draw_focus_annotation, draw_observation_rings,
    monotone_curve, resolve_pose,
)


_STRING_LIKE = (str, bytes, bytearray)


def _input_error(path: str, message: str) -> ValueError:
    return ValueError(f"{path}: {message}")


def _masked_entry_count(value) -> int | None:
    if np.ma.isMaskedArray(value):
        return int(np.ma.count_masked(value))
    if isinstance(value, (list, tuple)):
        nested = [_masked_entry_count(item) for item in value]
        found = [count for count in nested if count is not None]
        return sum(found) if found else None
    return None


def _array(value, *, path: str, dtype=None) -> np.ndarray:
    masked_count = _masked_entry_count(value)
    if masked_count is not None:
        noun = "entry" if masked_count == 1 else "entries"
        raise _input_error(
            path,
            f"masked arrays are not currently supported ({masked_count} masked {noun})",
        )
    try:
        return np.asarray(value, dtype=dtype)
    except (TypeError, ValueError) as exc:
        raise _input_error(path, "must have a regular array shape") from exc


def _numeric_array(
    value, *, path: str, dimensions: tuple[int, ...], allow_empty: bool = False
) -> np.ndarray:
    array = _array(value, path=path)
    if array.ndim not in dimensions:
        expected = " or ".join(str(item) for item in dimensions)
        raise _input_error(path, f"must be a {expected}-dimensional numeric array")
    if not allow_empty and (array.size == 0 or any(size == 0 for size in array.shape)):
        raise _input_error(path, "must contain at least one observation")
    if array.dtype.kind not in "iuf":
        raise _input_error(path, "must contain only real numbers")
    if not np.isfinite(array).all():
        raise _input_error(path, "must contain only finite numbers")
    return array


def _line_y_array(value) -> np.ndarray:
    """Ordinary line-only admission: NaN is a break, never an imputed value."""
    array = _array(value, path="line.ys")
    if array.ndim not in (1, 2):
        raise _input_error("line.ys", "must be a 1 or 2-dimensional numeric array")
    if array.size == 0 or any(size == 0 for size in array.shape):
        raise _input_error("line.ys", "must contain at least one observation")
    if array.dtype.kind not in "iuf":
        raise _input_error("line.ys", "must contain only real numbers")
    if np.isinf(array).any():
        raise _input_error("line.ys", "must contain only finite numbers or NaN breaks; infinity is unsupported")
    for index, row in enumerate(np.atleast_2d(array)):
        if not np.isfinite(row).any():
            raise _input_error(f"line.ys[{index}]", "all-missing series must contain at least one finite observation")
    return array


def _category_vector(
    value, *, path: str, allow_empty: bool = False
) -> tuple[np.ndarray, np.ndarray]:
    # Preserve original scalar identities for this check: ordinary NumPy dtype
    # inference can turn ["nan", np.nan] into two indistinguishable strings.
    # The object view is admission-only; canonical category dtype, comparison,
    # and ordering still follow the existing path below.
    original = _array(value, path=path, dtype=object)
    if original.ndim == 1:
        for index, item in enumerate(original.tolist()):
            numeric = isinstance(item, (int, float, complex, np.integer,
                                        np.floating, np.complexfloating))
            if numeric and not np.isfinite(item):
                raise _input_error(f"{path}[{index}]", "numeric category values must be finite")
    array = _array(value, path=path)
    if array.ndim != 1:
        raise _input_error(path, "must be a one-dimensional category sequence")
    if not allow_empty and array.size == 0:
        raise _input_error(path, "must contain at least one category")
    for index, item in enumerate(array.tolist()):
        try:
            hash(item)
        except TypeError as exc:
            raise _input_error(f"{path}[{index}]", "category values must be hashable") from exc
        if isinstance(item, (int, float, np.integer, np.floating)) and not np.isfinite(item):
            raise _input_error(f"{path}[{index}]", "numeric category values must be finite")
    try:
        _, first = np.unique(array, return_index=True)
        unique = array[np.sort(first)]
    except TypeError as exc:
        raise _input_error(path, "category values must be mutually comparable") from exc
    return array, unique


def _same_length(*items: tuple[str, np.ndarray]) -> None:
    lengths = {len(array) for _, array in items}
    if len(lengths) > 1:
        observed = ", ".join(f"{path}={len(array)}" for path, array in items)
        raise _input_error(items[0][0], f"paired vectors must have equal lengths ({observed})")


def _ordered_ecdf_rows(value, *, path: str, expected: int) -> list:
    """Row metadata in written order, read only from an ordered container.

    The container rule matches ``_series_key_order``: a list, tuple, or
    one-dimensional array is read. Sets, frozensets, mappings, and iterators
    are rejected before ``list()``, so hash order cannot become row
    attribution and a set iterator is not consumed. ``line_styles`` is not
    read here; it stays a mapping from series keys to rhythms.
    """
    if isinstance(value, (list, tuple)):
        result = list(value)
    elif np.ma.isMaskedArray(value):
        raise _input_error(path, "masked arrays are not currently supported")
    elif isinstance(value, np.ndarray):
        if value.ndim != 1:
            raise _input_error(path, "must be a list, tuple, or one-dimensional array")
        result = list(value)
    elif isinstance(value, _STRING_LIKE):
        raise _input_error(path, f"must be a non-string sequence with exactly {expected} entries")
    elif isinstance(value, (set, frozenset)) or isinstance(value, Mapping):
        raise _input_error(path, "must be an ordered sequence")
    else:
        raise _input_error(path, "must be a list, tuple, or one-dimensional array")
    if len(result) != expected:
        raise _input_error(path, f"expected {expected} entries, found {len(result)}")
    return result


def _metadata(value, *, path: str, expected: int) -> list:
    """Positional metadata in the caller's written order.

    A set or frozenset, including a subclass, has no written position. Reject
    it before iteration so hash order cannot assign a label, key, slot, or
    axis name. Sorting is not a repair.
    """
    if isinstance(value, _STRING_LIKE):
        raise _input_error(path, f"must be a non-string sequence with exactly {expected} entries")
    if isinstance(value, (set, frozenset)):
        # Reject before list() so hash order cannot become a positional assignment.
        raise _input_error(path, "must be an ordered sequence")
    try:
        result = list(value)
    except TypeError as exc:
        raise _input_error(path, f"must be a sequence with exactly {expected} entries") from exc
    if len(result) != expected:
        raise _input_error(path, f"expected {expected} entries, found {len(result)}")
    return result


def _explicit_order(value, *, observed: Sequence) -> list:
    """Category positions for ``strip_summary.order``.

    A set or frozenset, including a subclass, is rejected before iteration.
    Hash order would move entire categories. It is not repaired by sorting,
    and it does not relabel a numeric row.
    """
    if isinstance(value, _STRING_LIKE):
        raise _input_error("strip_summary.order", "must be a non-string sequence of unique categories")
    if isinstance(value, (set, frozenset)):
        # Reject before list() so hash order cannot move entire categories.
        raise _input_error("strip_summary.order", "must be an ordered sequence of unique categories")
    try:
        order = list(value)
    except TypeError as exc:
        raise _input_error("strip_summary.order", "must be a sequence of unique categories") from exc
    positions = {}
    for index, item in enumerate(order):
        try:
            duplicate = item in positions
            positions[item] = index
        except TypeError as exc:
            raise _input_error(f"strip_summary.order[{index}]", "category values must be hashable") from exc
        if duplicate:
            raise _input_error(f"strip_summary.order[{index}]", f"duplicate category {item!r}")
        if isinstance(item, (int, float, np.integer, np.floating)) and not np.isfinite(item):
            raise _input_error(f"strip_summary.order[{index}]", "numeric category values must be finite")
    for item in observed:
        if item not in positions:
            raise _input_error("strip_summary.order", f"observed category {item!r} is missing")
    return order


def _distribution_datasets(values, *, path: str) -> list[np.ndarray]:
    """Admit one finite dataset, or several independently sized ones.

    A flat numeric sequence is one dataset. A nested sequence contains one
    one-dimensional dataset per entry. A two-dimensional array uses each row.
    Histogram and the empirical CDF share this structural admission; ``path``
    is only the error prefix. The empirical CDF then requires every original
    scalar to be an exact finite binary64 coordinate. That narrower check does
    not change histogram admission.
    """
    if isinstance(values, (list, tuple)):
        if not values:
            raise _input_error(path, "must contain at least one observation")
        item_dimensions = [_array(item, path=f"{path}[{index}]").ndim
                           for index, item in enumerate(values)]
        if all(dimension == 0 for dimension in item_dimensions):
            return [_numeric_array(values, path=path, dimensions=(1,))]
        if any(dimension == 0 for dimension in item_dimensions):
            raise _input_error(
                path,
                "must be one numeric dataset or a sequence of one-dimensional datasets; scalar and nested values cannot be mixed",
            )
        return [
            _numeric_array(item, path=f"{path}[{index}]", dimensions=(1,))
            for index, item in enumerate(values)
        ]

    array = _numeric_array(values, path=path, dimensions=(1, 2))
    return [array] if array.ndim == 1 else [row for row in array]


def _histogram_datasets(values) -> list[np.ndarray]:
    return _distribution_datasets(values, path="histogram.values")


def _validate_bins(datasets: list[np.ndarray], bins) -> np.ndarray:
    try:
        return np.histogram_bin_edges(np.concatenate(datasets), bins=bins)
    except (TypeError, ValueError) as exc:
        raise _input_error("histogram.bins", f"invalid bin specification: {exc}") from exc


_POINT_MARKERS = tuple(marker for marker, _size in LINE_IDENTITIES)


def _category_text(key) -> str:
    if isinstance(key, np.generic):
        key = key.item()
    return repr(key)


def _point_slot_list(series_slots, observed, *, path: str):
    """Slots aligned with observed keys, or None when the mapping is omitted.

    Inactive keys are validated and ignored. Slot values follow the line-slot
    rule: nonnegative Python or NumPy integers, never booleans.
    """
    if series_slots is None:
        return None
    if np.ma.isMaskedArray(series_slots):
        raise _input_error(path, "masked arrays are not currently supported")
    if isinstance(series_slots, _STRING_LIKE) or not isinstance(series_slots, Mapping):
        raise _input_error(path, "must be a mapping from series keys to nonnegative integer slots")
    validated = {}
    for key, slot in series_slots.items():
        if np.ma.isMaskedArray(slot):
            raise _input_error(path, "masked arrays are not currently supported")
        if isinstance(slot, (bool, np.bool_)) or not isinstance(slot, (int, np.integer)) or slot < 0:
            raise _input_error(f"{path}[{key!r}]", "must be a nonnegative integer (not boolean)")
        validated[key] = int(slot)
    assigned = []
    for key in observed:
        try:
            assigned.append(_category_key_value(validated, key))
        except KeyError:
            raise _input_error(path, f"observed series {_category_text(key)} has no slot") from None
    return assigned


def _reject_anonymous_point_slots(series_slots, *, path: str, anonymous: bool) -> None:
    if anonymous and series_slots is not None:
        raise _input_error(
            path,
            "keyed slots require an explicit series; anonymous points have no series keys",
        )


def _category_key_value(mapping, key):
    """Return a category mapping entry, using the series_slots scalar fallback.

    ``_category_vector`` already applies NumPy's mixed-type string coercion.
    ``series=[0, "A"]`` is stored as the string ``"0"``, so an integer key
    ``0`` does not match it. This lookup does not coerce a second time.
    """
    if key in mapping:
        return mapping[key]
    if isinstance(key, np.generic):
        plain = key.item()
        if plain in mapping:
            return mapping[plain]
    raise KeyError(key)


_POINT_STYLE_MARKERS = {
    "circle": "o",
    "square": "s",
    "triangle": "^",
    "diamond": "D",
}


def _real_number(value):
    if isinstance(value, (bool, np.bool_)) or np.ma.isMaskedArray(value):
        return None
    if isinstance(value, (int, np.integer, float, np.floating)):
        number = float(value)
        if np.isfinite(number):
            return number
    return None


def _parse_point_style_record(value, path) -> dict:
    if np.ma.isMaskedArray(value):
        raise _input_error(path, "masked arrays are not currently supported")
    if isinstance(value, _STRING_LIKE) or not isinstance(value, Mapping):
        raise _input_error(path, "must be a mapping of marker fields (size, alpha, marker)")
    parsed = {}
    for field, item in value.items():
        field_path = f"{path}[{field!r}]"
        if field not in ("size", "alpha", "marker"):
            raise _input_error(field_path, "unknown field")
        if np.ma.isMaskedArray(item):
            raise _input_error(field_path, "masked arrays are not currently supported")
        if field == "marker":
            if not isinstance(item, str) or item not in _POINT_STYLE_MARKERS:
                raise _input_error(field_path, "must be circle, square, triangle, or diamond")
            parsed["marker"] = _POINT_STYLE_MARKERS[item]
            continue
        number = _real_number(item)
        if field == "size":
            if number is None or number <= 0:
                raise _input_error(field_path, "must be a finite positive marker area (not boolean)")
            parsed["size"] = number
        else:
            if number is None or not 0 <= number <= 1:
                raise _input_error(field_path, "must be a finite opacity from 0 through 1 (not boolean)")
            parsed["alpha"] = number
    return parsed


def _parse_point_style(value, *, path: str) -> dict:
    if value is None:
        return {}
    return _parse_point_style_record(value, path)


def _parse_series_styles(value, *, path: str) -> dict:
    if value is None:
        return {}
    if np.ma.isMaskedArray(value):
        raise _input_error(path, "masked arrays are not currently supported")
    if isinstance(value, _STRING_LIKE) or not isinstance(value, Mapping):
        raise _input_error(path, "must be a mapping from series keys to marker styles")
    return {
        key: _parse_point_style_record(record, f"{path}[{key!r}]")
        for key, record in value.items()
    }


def _reject_anonymous_series_styles(series_styles, *, path: str, anonymous: bool) -> None:
    if anonymous and series_styles is not None:
        raise _input_error(
            path,
            "keyed styles require an explicit series; anonymous points have no series keys",
        )


def _layered_point_style(slot_marker, point_style, series_style):
    """Profile/slot glyph, then plot-wide style, then one series record.

    Size and alpha stay None when neither record sets them, so the profile
    values are not rewritten. An empty record changes nothing.
    """
    marker = slot_marker
    size = None
    alpha = None
    for record in (point_style, series_style):
        if not record:
            continue
        if "marker" in record:
            marker = record["marker"]
        if "size" in record:
            size = record["size"]
        if "alpha" in record:
            alpha = record["alpha"]
    return marker, size, alpha


def _point_draw_kwargs(draw_kwargs, point_style, series_styles, label):
    series_style = {}
    if series_styles:
        try:
            series_style = _category_key_value(series_styles, label)
        except KeyError:
            series_style = {}
    marker, size, alpha = _layered_point_style(
        draw_kwargs.get("marker"), point_style, series_style)
    kwargs = dict(draw_kwargs)
    if marker is None:
        kwargs.pop("marker", None)
    else:
        kwargs["marker"] = marker
    if size is not None:
        kwargs["marker_size"] = size
    if alpha is not None:
        kwargs["marker_alpha"] = alpha
    return kwargs


def _prepare_point_styles(point_style, series_styles, *, plot: str, anonymous: bool):
    """Validate both controls before axes allocation.

    ``series_styles`` follows the anonymous-series rule used by ``series_slots``:
    any non-None mapping is rejected before its contents are read. Plot-wide
    ``point_style`` remains valid for anonymous points.
    """
    parsed_point = _parse_point_style(point_style, path=f"{plot}.point_style")
    _reject_anonymous_series_styles(
        series_styles, path=f"{plot}.series_styles", anonymous=anonymous)
    parsed_series = ({} if anonymous else
                     _parse_series_styles(series_styles, path=f"{plot}.series_styles"))
    return parsed_point, parsed_series


def _series_point_styles(series_keys, theme, assigned):
    """Color, and optional slot marker/edge kwargs, in first-appearance order.

    Omission yields the existing color cycle and no marker override. An assigned
    slot cycles color, theme edge, and the circle/square/triangle/diamond
    vocabulary independently. The edge is passed through even when it is None
    so ring/core does not fall back to a color lookup.
    """
    if assigned is None:
        for label, color in zip(series_keys, series_colors(theme)):
            yield label, color, {}
        return
    for label, slot in zip(series_keys, assigned):
        color = theme.series[slot % len(theme.series)]
        marker = _POINT_MARKERS[slot % len(_POINT_MARKERS)]
        edge = theme.series_edges[slot % len(theme.series_edges)] if theme.series_edges else None
        yield label, color, {"marker": marker, "resolved_edge": edge}


# Explicit draw_order keeps every observation layer in [2, 5). Summary bars
# start at z=5, so strip medians stay above the points from this call.
_POINT_DEPTH_FLOOR = 2.0
_POINT_DEPTH_LIMIT = 5.0
_POINT_LAYER_FRACTIONS = (
    ("glow", 0.08),
    ("edge", 0.32),
    ("primary", 0.56),
    ("core", 0.80),
)


def _reject_anonymous_point_orders(draw_order, legend_order, *, plot: str, anonymous: bool) -> None:
    """Reject either order before reading it when the points have no series."""
    if not anonymous:
        return
    if draw_order is not None:
        raise _input_error(
            f"{plot}.draw_order",
            "draw order requires an explicit series; anonymous points have no series keys",
        )
    if legend_order is not None:
        raise _input_error(
            f"{plot}.legend_order",
            "legend order requires an explicit series; anonymous points have no series keys",
        )


def _declared_slot_key(series_slots, item) -> bool:
    """True when item is a key of the supplied series_slots mapping."""
    if series_slots is None:
        return False
    try:
        if item in series_slots:
            return True
    except TypeError:
        return False
    if isinstance(item, np.generic):
        plain = item.item()
        try:
            return plain in series_slots
        except TypeError:
            return False
    return False


def _series_key_order(value, *, path: str, active, series_slots):
    """Validate an explicit series order. None means the argument was omitted.

    Every active series appears once. Duplicates and unknown keys are rejected.
    A key declared in ``series_slots`` but absent from the data is allowed.
    Only lists, tuples, and one-dimensional arrays are read. Other containers
    are rejected before iteration.
    """
    if value is None:
        return None
    if isinstance(value, (list, tuple)):
        order = list(value)
    elif np.ma.isMaskedArray(value):
        raise _input_error(path, "masked arrays are not currently supported")
    elif isinstance(value, np.ndarray):
        if value.ndim != 1:
            raise _input_error(path, "must be a list, tuple, or one-dimensional array")
        order = list(value)
    elif isinstance(value, _STRING_LIKE):
        raise _input_error(path, "must be a non-string sequence of series keys")
    elif isinstance(value, (set, frozenset)) or isinstance(value, Mapping):
        # Reject before list() so hash order cannot become a paint or legend sequence.
        raise _input_error(path, "must be an ordered sequence of series keys")
    else:
        raise _input_error(path, "must be a list, tuple, or one-dimensional array")
    positions = {}
    for index, item in enumerate(order):
        item_path = f"{path}[{index}]"
        try:
            duplicate = item in positions
            positions[item] = index
        except TypeError as exc:
            raise _input_error(item_path, "series keys must be hashable") from exc
        if duplicate:
            raise _input_error(item_path, f"duplicate series {_category_text(item)}")
        if isinstance(item, (int, float, np.integer, np.floating)) and not np.isfinite(item):
            raise _input_error(item_path, "numeric series keys must be finite")
    matched = set()
    for key in active:
        try:
            index = _category_key_value(positions, key)
        except KeyError:
            raise _input_error(path, f"observed series {_category_text(key)} is missing") from None
        if index in matched:
            raise _input_error(path, f"duplicate series {_category_text(key)}")
        matched.add(index)
    for index, item in enumerate(order):
        if index in matched:
            continue
        if not _declared_slot_key(series_slots, item):
            raise _input_error(f"{path}[{index}]", f"unknown series {_category_text(item)}")
    return order


def _active_key_sequence(order, active_keys):
    """Active keys in explicit-order sequence, skipping inactive slot keys."""
    positions = {item: index for index, item in enumerate(order)}
    ranked = [(_category_key_value(positions, key), key) for key in active_keys]
    ranked.sort(key=lambda pair: pair[0])
    return [key for _, key in ranked]


def _bounded_point_zorders(index: int, count: int) -> dict:
    """Depths for one series so the whole series sits under the next series.

    Index 0 is the back. Every layer stays strictly below the summary-bar floor.
    """
    slot = (_POINT_DEPTH_LIMIT - _POINT_DEPTH_FLOOR) / count
    base = _POINT_DEPTH_FLOOR + index * slot
    return {name: base + fraction * slot for name, fraction in _POINT_LAYER_FRACTIONS}


def _point_paint_plan(styles, draw_order):
    """Paint tuples ``(label, color, draw kwargs, layer z or None)``.

    Omitted ``draw_order`` keeps first appearance and the profile depths.
    """
    if draw_order is None:
        return [(label, color, kwargs, None) for label, color, kwargs in styles]
    appearance = [label for label, _, _ in styles]
    sequence = _active_key_sequence(draw_order, appearance)
    count = len(sequence)
    by_key = {label: (color, kwargs) for label, color, kwargs in styles}
    plan = []
    for index, key in enumerate(sequence):
        color, kwargs = _category_key_value(by_key, key)
        plan.append((key, color, kwargs, _bounded_point_zorders(index, count)))
    return plan


# One identifier per scatter or strip_summary call that records a legend order.
_LEGEND_CALL_IDS = count()


def _stamp_legend_ranks(owned, desired_keys) -> None:
    """Record this call's identifier and a local reading rank on its handles."""
    if not owned:
        return
    call_id = next(_LEGEND_CALL_IDS)
    positions = {key: index for index, key in enumerate(desired_keys)}
    for key, handle in owned:
        handle._figurestead_legend_rank = (call_id, _category_key_value(positions, key))


def _apply_point_legend(ax, theme, series_keys, owned, appearance, draw_order, legend_order) -> None:
    """Refresh the ordinary legend without letting paint order replace it.

    Omitted orders leave handles unranked, so legend collection stays native.
    An explicit order ranks only this call's handles. A later rebuild keeps
    those ranks and leaves unranked artists in place. One series still omits
    its ordinary legend.
    """
    if draw_order is not None or legend_order is not None:
        desired = appearance if legend_order is None else _active_key_sequence(legend_order, appearance)
        _stamp_legend_ranks(owned, desired)
    if len(series_keys) > 1:
        style_legend(ax, theme)


def strip_summary(groups, values, *, series=None, series_slots=None,
                  point_style=None, series_styles=None,
                  draw_order=None, legend_order=None, order=None, spec=None,
                  theme="slipware", profile="deep_scope", ax=None, seed=42):
    """Jittered categorical points with class-level median bars.

    An explicit order must be unique and include every observed group.
    A set or frozenset, including a subclass, is rejected before axes change.
    ``order=["early", "late"]`` places those whole categories; hash order is
    not sorted into a sequence, and this argument does not relabel a row.
    Omitted series are anonymous and do not contribute legend entries.
    Counts occupy a separate row between the bottom axis and category labels;
    they do not consume data space or change the y limits.

    ``series_slots`` optionally maps series keys to nonnegative integer slots
    (Python or NumPy integers, not booleans). Omission keeps first-appearance
    colors and the profile's circle marks. An explicit mapping must include
    every observed key; inactive keys are allowed and still validated. Repeated
    slots share one style. Colors and the circle/square/triangle/diamond cycle
    follow the slot. Theme edges follow the slot on the ring/core profile that
    already draws them; filled profiles keep their face and field edge. The
    map is independent of row order, group order, and drawing order. It does
    not change which observations are included, seeded jitter, x-group order,
    per-group counts, or pooled group medians. Keyed slots on anonymous points
    are rejected before axes are created or styled. Explicit category ``0`` is
    a series. Underscore labels stay literal.

    ``point_style`` optionally sets plot-wide ``size`` (primary marker area in
    pt²), ``alpha`` (opacity from 0 through 1), and ``marker`` (``circle``,
    ``square``, ``triangle``, or ``diamond``). ``series_styles`` maps series
    keys to partial records of those same fields. Resolution is the profile
    and slot glyph, then ``point_style``, then that series' record. Empty
    mappings change nothing. Unknown fields are rejected. Inactive style keys
    are validated. Keyed styles on anonymous points are rejected before axes
    are created or styled; a plot-wide style may still apply. Alpha 0 draws
    no observation ink and still leaves every observation in the data, counts,
    and pooled medians. Colors, slots, drawing order, and legend order stay
    as they are. Lighter marks are not a foreground drawing-order control.

    ``draw_order`` lists series keys from back to front. ``legend_order`` lists
    them in legend reading order. Both are optional. ``order`` remains the
    x-axis group order only. Omitting both leaves painting and the legend
    unchanged. ``legend_order`` alone does not change painting. ``draw_order``
    alone does not change the legend. An explicit order must name every active
    series once. Only a list, tuple, or one-dimensional array is accepted.
    Sets, frozensets, mappings, iterators, and other containers are rejected
    before they are read and before axes are created or changed. Duplicates
    and unknown keys are rejected. Keys declared in
    ``series_slots`` but absent from the data may be included; they add no
    artist and no legend entry. Anonymous points are rejected before axes are
    created or changed. Key matching follows ``series_slots``, including
    mixed-type string coercion and literal underscore labels. A single series
    still omits its ordinary legend. Explicit drawing stacks glow, theme edge,
    primary mark, and core of each background series under every layer of each
    foreground series, and keeps those observations below the median bars.
    Only observations from this call are reordered. A later legend rebuild
    reorders this call's handles only inside the positions they occupy.
    Colors, slots, resolved point styles, inclusion, offsets, seeded jitter,
    counts, pooled medians, and axis limits stay as they are.
    """
    groups, _ = _category_vector(groups, path="strip_summary.groups", allow_empty=True)
    values = _numeric_array(
        values, path="strip_summary.values", dimensions=(1,), allow_empty=True
    )
    anonymous_series = series is None
    if anonymous_series:
        series = np.zeros(len(values), dtype=int)
        series_keys = np.unique(series)
    else:
        series, series_keys = _category_vector(
            series, path="strip_summary.series", allow_empty=True
        )
    _same_length(
        ("strip_summary.groups", groups),
        ("strip_summary.values", values),
        ("strip_summary.series", series),
    )
    observed = list(dict.fromkeys(groups.tolist()))
    order = observed if order is None else _explicit_order(order, observed=observed)
    _reject_anonymous_point_slots(
        series_slots, path="strip_summary.series_slots", anonymous=anonymous_series)
    assigned = None if anonymous_series else _point_slot_list(
        series_slots, series_keys, path="strip_summary.series_slots")
    point_style, series_styles = _prepare_point_styles(
        point_style, series_styles, plot="strip_summary", anonymous=anonymous_series)
    _reject_anonymous_point_orders(
        draw_order, legend_order, plot="strip_summary", anonymous=anonymous_series)
    draw_order = _series_key_order(
        draw_order, path="strip_summary.draw_order", active=series_keys, series_slots=series_slots)
    legend_order = _series_key_order(
        legend_order, path="strip_summary.legend_order", active=series_keys, series_slots=series_slots)
    spec = spec or PlotSpec("Strip summary")
    theme, profile = resolve(theme, profile)
    fig, ax = ensure_axes(ax, note=bool(spec.note))
    style_axes(ax, theme, profile, spec)
    rng = np.random.default_rng(seed)
    positions = {name: index for index, name in enumerate(order)}
    # Keep existing per-observation jitter while color/legend ownership follows
    # first appearance. Validation above retains the sortable category boundary.
    jitter = np.empty(len(values))
    for label in np.unique(series):
        mask = series == label
        jitter[mask] = rng.uniform(-0.13, 0.13, size=mask.sum())

    styles = list(_series_point_styles(series_keys, theme, assigned))
    owned = []
    for label, color, draw_kwargs, layer_zorder in _point_paint_plan(styles, draw_order):
        mask = series == label
        x = np.array([positions[item] for item in groups[mask]], dtype=float)
        x += jitter[mask]
        points = draw_points(ax, x, values[mask], color=color, theme=theme,
                    profile=profile, label="_nolegend_" if anonymous_series else str(label),
                    layer_zorder=layer_zorder,
                    **_point_draw_kwargs(draw_kwargs, point_style, series_styles, label))
        if not anonymous_series:
            authored_label(points, label)
            owned.append((label, points))

    ax.set_xticks(range(len(order)), order)
    # Keep counts out of the observation rectangle, including caller-authored
    # y domains. Point-based spacing follows export DPI and figure resizing;
    # the lower category row participates in Matplotlib's normal axis layout.
    ticks = ax.xaxis.get_major_ticks()
    tick_extents = [tick.get_tick_padding() for tick in ticks]
    outward = max(tick_extents, default=0)
    count_transform = ax.get_xaxis_transform() + ScaledTranslation(
        0, -(outward + 2) / 72, fig.dpi_scale_trans
    )
    if positions:
        # Tick-label padding is measured from each tick's *outward* extent,
        # which is zero for inward ticks and half the length for inout ticks.
        # Keep a shared count row clear even if individual tick extents differ.
        category_pad = 12 + outward - min(tick_extents)
        ax.tick_params(axis="x", which="major",
                       pad=max(category_pad, *(tick.get_pad() for tick in ticks)))

    for name, x in positions.items():
        selected = values[groups == name]
        if selected.size:
            draw_summary_line(ax, x - 0.28, x + 0.28, float(np.median(selected)),
                              theme=theme, profile=profile)
        count = ax.text(x, 0, f"n={selected.size}", transform=count_transform,
                        ha="center", va="top", color=theme.secondary, fontsize=6.2,
                        fontfamily="DejaVu Sans Mono")
        count._figurestead_strip_count = True

    ax.set_xlim(-0.55, len(order) - 0.45)
    _apply_point_legend(
        ax, theme, series_keys, owned, [label for label, _, _ in styles],
        draw_order, legend_order)
    add_note(ax, spec, theme)
    return fig, ax


def _finite_focus_component(value, path: str) -> None:
    _real_coordinate(value, path)


def _supplied_coordinate_scalars(value):
    """Scalars in the type the caller passed, before a dtype promotion.

    Sequences are walked as written, including lists, tuples, deques, and
    ``UserList``. NumPy would otherwise promote a mixed sequence and round an
    integer such as ``2**53 + 1`` before this check can see it. A
    one-dimensional array is read from its own dtype, so an int64 entry stays
    that integer. ``None`` means those original scalars cannot be read.
    """
    if np.ma.isMaskedArray(value):
        return None
    if isinstance(value, np.ndarray):
        if value.ndim == 1:
            return value.tolist()
        return None
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return list(value)
    return None


def _same_observation_coordinate(original, target: float) -> bool:
    """True when ``original`` is exactly the binary64 coordinate already stored.

    ``float(2**53) == 2**53 + 1`` is true, so a comparison after conversion
    would treat a neighboring integer as the focus target. The original has
    to survive the same exact conversion the focus target already passed.
    """
    try:
        coordinate = _real_coordinate(original, "scatter.focus.observations")
    except ValueError:
        return False
    return coordinate == target


def _require_scatter_focus(focus, x, y, supplied_x, supplied_y) -> None:
    """Admit one focus annotation before axes are created or changed.

    An explicit list must match an original input pair from this call before
    any axes change. The shared caption position is not required to be one of
    those pairs. Omitting the list keeps the single-point callout.
    """
    if focus is None:
        return
    if not isinstance(focus, FocusAnnotation):
        raise _input_error("scatter.focus", "must be a FocusAnnotation")
    if focus.observations is not None:
        if (supplied_x is None or supplied_y is None
                or len(supplied_x) != len(x) or len(supplied_y) != len(y)):
            raise _input_error(
                "scatter.focus.observations",
                "must be an observation in this scatter call",
            )
        plotted_x, plotted_y = supplied_x, supplied_y
        for index, (ox, oy) in enumerate(focus.observations):
            matched = any(
                _same_observation_coordinate(sx, ox) and _same_observation_coordinate(sy, oy)
                for sx, sy in zip(plotted_x, plotted_y)
            )
            if not matched:
                raise _input_error(
                    f"scatter.focus.observations[{index}]",
                    "must be an observation in this scatter call",
                )
        return
    _finite_focus_component(focus.x, "scatter.focus.x")
    _finite_focus_component(focus.y, "scatter.focus.y")
    if not isinstance(focus.label, str):
        raise _input_error("scatter.focus.label", "must be a string")
    offset = focus.offset
    if (isinstance(offset, _STRING_LIKE) or isinstance(offset, (set, frozenset))
            or isinstance(offset, Mapping) or np.ma.isMaskedArray(offset)
            or not isinstance(offset, (tuple, list)) or len(offset) != 2):
        raise _input_error("scatter.focus.offset", "must be a pair of finite real numbers")
    _finite_focus_component(offset[0], "scatter.focus.offset[0]")
    _finite_focus_component(offset[1], "scatter.focus.offset[1]")


def scatter(x, y, *, series=None, series_slots=None, point_style=None,
            series_styles=None, draw_order=None, legend_order=None, spec=None,
            theme="slipware", profile="deep_scope", ax=None,
            focus: FocusAnnotation | None = None):
    """Draw paired finite numeric vectors; omitted series have no legend entry.

    ``series_slots`` optionally maps series keys to nonnegative integer slots
    (Python or NumPy integers, not booleans). Omission keeps first-appearance
    colors and the profile's circle marks. An explicit mapping must include
    every observed key; inactive keys are allowed and still validated. Repeated
    slots share one style. Colors and the circle/square/triangle/diamond cycle
    follow the slot. Theme edges follow the slot on the ring/core profile that
    already draws them; filled profiles keep their face and field edge. The
    map is independent of row order and drawing order. It does not change
    which points are drawn. Keyed slots on anonymous points are rejected before
    axes are created or styled. Explicit category ``0`` is a series. Underscore
    labels stay literal. A single series still omits its ordinary legend.

    ``point_style`` optionally sets plot-wide ``size`` (primary marker area in
    pt²), ``alpha`` (opacity from 0 through 1), and ``marker`` (``circle``,
    ``square``, ``triangle``, or ``diamond``). ``series_styles`` maps series
    keys to partial records of those same fields. Resolution is the profile
    and slot glyph, then ``point_style``, then that series' record. Empty
    mappings change nothing. Unknown fields are rejected. Inactive style keys
    are validated. Keyed styles on anonymous points are rejected before axes
    are created or styled; a plot-wide style may still apply. Alpha 0 draws
    no observation ink and still leaves every point in the data. Colors,
    slots, drawing order, and legend order stay as they are. Lighter marks
    are not a foreground drawing-order control.

    ``draw_order`` lists series keys from back to front. ``legend_order`` lists
    them in legend reading order. Both are optional. Omitting both leaves
    painting and the legend unchanged. ``legend_order`` alone does not change
    painting. ``draw_order`` alone does not change the legend. An explicit
    order must name every active series once. Only a list, tuple, or
    one-dimensional array is accepted. Sets, frozensets, mappings, iterators,
    and other containers are rejected before they are read and before axes
    are created or changed. Duplicates and unknown keys are rejected. Keys
    declared in ``series_slots`` but absent from the data may
    be included; they add no artist and no legend entry. Anonymous points are
    rejected before axes are created or changed. Key matching follows
    ``series_slots``, including mixed-type string coercion and literal
    underscore labels. A single series still omits its ordinary legend.
    Explicit drawing stacks glow, theme edge, primary mark, and core of each
    background series under every layer of each foreground series. Only
    observations from this call are reordered. A later legend rebuild
    reorders this call's handles only inside the positions they occupy.
    Colors, slots, resolved point styles, which points are drawn, and axis
    limits stay as they are.

    ``focus`` optionally draws one ``FocusAnnotation``. Omitting it leaves
    scatter rendering unchanged. A single point, with no observation list,
    draws the existing focus callout. An explicit ``observations`` list marks
    those plotted pairs with open rings and no others. Each pair must match
    an original observation in this call, read from the supplied sequence
    before a dtype promotion. A plotted value that only rounds onto the focus
    coordinate is not that observation. When those original scalars cannot be
    read, the explicit list is rejected. The author supplies
    ``label_position`` in data coordinates; that caption need not be a plotted
    point and does not move the limits. The rings do not choose a caption position, fit an
    enclosure, or change limits, data, series treatment, or the legend.
    Invalid focus is rejected before caller-owned axes are created or changed.
    """
    supplied_x = supplied_y = None
    if isinstance(focus, FocusAnnotation) and focus.observations is not None:
        supplied_x = _supplied_coordinate_scalars(x)
        supplied_y = _supplied_coordinate_scalars(y)
    x = _numeric_array(x, path="scatter.x", dimensions=(1,))
    y = _numeric_array(y, path="scatter.y", dimensions=(1,))
    anonymous_series = series is None
    if anonymous_series:
        series = np.zeros(len(x), dtype=int)
        series_keys = np.unique(series)
    else:
        series, series_keys = _category_vector(series, path="scatter.series")
    _same_length(("scatter.x", x), ("scatter.y", y), ("scatter.series", series))
    _require_scatter_focus(focus, x, y, supplied_x, supplied_y)
    _reject_anonymous_point_slots(
        series_slots, path="scatter.series_slots", anonymous=anonymous_series)
    assigned = None if anonymous_series else _point_slot_list(
        series_slots, series_keys, path="scatter.series_slots")
    point_style, series_styles = _prepare_point_styles(
        point_style, series_styles, plot="scatter", anonymous=anonymous_series)
    _reject_anonymous_point_orders(
        draw_order, legend_order, plot="scatter", anonymous=anonymous_series)
    draw_order = _series_key_order(
        draw_order, path="scatter.draw_order", active=series_keys, series_slots=series_slots)
    legend_order = _series_key_order(
        legend_order, path="scatter.legend_order", active=series_keys, series_slots=series_slots)
    spec = spec or PlotSpec("Scatter")
    theme, profile = resolve(theme, profile)
    fig, ax = ensure_axes(ax, note=bool(spec.note))
    style_axes(ax, theme, profile, spec)
    styles = list(_series_point_styles(series_keys, theme, assigned))
    owned = []
    for label, color, draw_kwargs, layer_zorder in _point_paint_plan(styles, draw_order):
        mask = series == label
        points = draw_points(ax, x[mask], y[mask], color=color, theme=theme,
                    profile=profile, label="_nolegend_" if anonymous_series else str(label),
                    layer_zorder=layer_zorder,
                    **_point_draw_kwargs(draw_kwargs, point_style, series_styles, label))
        if not anonymous_series:
            authored_label(points, label)
            owned.append((label, points))
    _apply_point_legend(
        ax, theme, series_keys, owned, [label for label, _, _ in styles],
        draw_order, legend_order)
    if focus is not None:
        if focus.observations is None:
            draw_focus_annotation(ax, focus, theme)
        else:
            draw_observation_rings(ax, focus, theme)
    add_note(ax, spec, theme)
    return fig, ax


def line(x, ys, *, labels=None, series_slots=None, series_keys=None, line_styles=None, spec=None, theme="slipware",
         profile="deep_scope", ax=None, pose=None, focus: FocusAnnotation | None = None,
         direct_labels=False, marker_stride=1):
    """Draw numeric series sharing a finite x vector; NaN y breaks ordinary lines.

    ``direct_labels=True`` requests an atomic right-gutter replacement for the
    ordinary legend on 2–3 default-line series. It requires strictly increasing
    shared x, printable single-line ASCII, linear axes, all observations inside
    both resolved domains and fully contained terminal markers. Unsupported
    geometry/text/layout or insufficient measured space uses the ordinary legend.
    Tight/constrained layout, custom clipping and explicit poses are unsupported.
    The private ``ax._figurestead_direct_labels.result`` records each draw's plan.

    ``series_slots`` optionally supplies one zero-based, nonnegative integer per
    input series (Python or NumPy integers, not booleans). Omission uses row
    positions. Carry the original slots when filtering or reordering rows, e.g.
    ``series_slots=[1, 2]`` retains the second/third colors and square/triangle
    default markers. Labels are display text only; duplicates are permitted.
    ``labels``, ``series_keys``, and ``series_slots`` assign by written
    position. A set or frozenset, including a subclass, is rejected before
    axes change.
    ``labels=["Measured", "Projected"]`` keeps the first row named Measured.
    ``line_styles`` stays a mapping from series keys to rhythms.

    Slots may repeat and have no upper bound. Colors, optional theme edges, and
    markers each cycle modulo their own sequence length: the default marker
    cycle is circle, square, upright triangle, diamond. An explicit pose keeps
    its own marker cycle, indexed by the same slots. Cycling is a style-selection
    rule, not a claim of distinguishability for additional series. Slots do not
    select line rhythm. Python slots carry marker/color identity; Python keys
    address authored line rhythm. Optional ``series_keys`` must be unique,
    nonblank strings aligned with rows. ``line_styles`` maps these keys to
    solid/dash/dot/dash-dot; missing active keys resolve to solid and inactive
    keys may remain in the mapping. Carry keys AND slots when rebuilding rows.
    Labels are never parsed as keys; rhythm has no inferred scientific meaning.
    Authored rhythm is supported only on the ordinary (non-pose) line route.

    ``marker_stride`` is a positive Python/NumPy integer (not bool or float),
    default 1. Mark indices 0, N, 2N, ... and the final observation, once each.
    This ordinary-line presentation control follows authored order, not x
    distance. It leaves all data/segments intact; unmarked observations lose
    their explicit point glyph. Cadence has no scientific meaning by itself.
    Sparse cadence is unsupported with explicit poses.

    NaN y means an explicit break on the ordinary static route. Each series
    needs finite evidence; infinities, masks and other sentinels are unsupported.
    Cadence uses finite original indices divisible by N plus every finite-run
    endpoint (including singletons). Rhythm restarts at gaps, not marker holes.
    Gapped figures use ordinary legends even when direct labels are requested.
    No interpolation, imputation or reconnection occurs.

    Appended calls refresh the ordinary legend for accumulated eligible labels.
    A fresh single-series call still omits its ordinary legend.
    """
    if isinstance(marker_stride, (bool, np.bool_)) or not isinstance(marker_stride, (int, np.integer)) or marker_stride < 1:
        raise _input_error("line.marker_stride", "must be a positive integer (not boolean)")
    marker_stride = int(marker_stride)
    if not isinstance(direct_labels, bool):
        raise _input_error("line.direct_labels", "must be boolean")
    x = _numeric_array(x, path="line.x", dimensions=(1,))
    ys = _line_y_array(ys)
    ys = np.atleast_2d(ys)
    if ys.shape[1] != len(x):
        raise _input_error(
            "line.ys",
            f"each series must match line.x length {len(x)}; found width {ys.shape[1]}",
        )
    labels = ([f"series {index + 1}" for index in range(len(ys))]
              if labels is None else _metadata(labels, path="line.labels", expected=len(ys)))
    if _masked_entry_count(series_slots) is not None:
        raise _input_error("line.series_slots", "masked arrays are not currently supported")
    slots = (list(range(len(ys))) if series_slots is None else
             _metadata(series_slots, path="line.series_slots", expected=len(ys)))
    for index, slot in enumerate(slots):
        if isinstance(slot, (bool, np.bool_)) or not isinstance(slot, (int, np.integer)) or slot < 0:
            raise _input_error(f"line.series_slots[{index}]", "must be a nonnegative integer (not boolean)")
    slots = [int(slot) for slot in slots]
    keys = None if series_keys is None else _metadata(series_keys, path="line.series_keys", expected=len(ys))
    if keys is not None:
        if any(not isinstance(key, str) or not key.strip() for key in keys):
            raise _input_error("line.series_keys", "must contain unique nonblank strings; keys address rhythm, not marker/color slots")
        if len(set(keys)) != len(keys):
            raise _input_error("line.series_keys", "must be unique")
    if line_styles is not None and keys is None:
        raise _input_error("line.line_styles", "requires series_keys; slots carry marker/color identity, keys address rhythm")
    rhythms = {"solid": "-", "dash": "--", "dot": ":", "dash-dot": "-."}
    if line_styles is not None:
        if not isinstance(line_styles, Mapping):
            raise _input_error("line.line_styles", "must be a mapping from series keys to named rhythms")
        for key, style in line_styles.items():
            if not isinstance(key, str) or not key.strip():
                raise _input_error("line.line_styles", "keys must be nonblank strings")
            if not isinstance(style, str) or style not in rhythms:
                raise _input_error("line.line_styles", "styles must be solid, dash, dot or dash-dot")
    resolved_rhythms = ([{} for _ in ys] if keys is None else
                        [{"linestyle": rhythms[(line_styles or {}).get(key, "solid")]} for key in keys])
    spec = spec or PlotSpec("Line")
    theme, profile = resolve(theme, profile)
    presentation = resolve_pose(pose)
    if line_styles is not None and presentation is not None:
        raise _input_error("line.line_styles", "authored rhythm is unsupported with explicit presentation poses")
    if marker_stride != 1 and presentation is not None:
        raise _input_error("line.marker_stride", "sparse cadence is unsupported with explicit presentation poses")
    if np.isnan(ys).any() and presentation is not None:
        raise _input_error("line.ys", "NaN breaks are unsupported with explicit presentation poses")
    if focus is not None and isinstance(focus, FocusAnnotation) and focus.observations is not None:
        raise _input_error("line.focus", "an explicit observation list is supported on scatter only")
    fig, ax = ensure_axes(ax, note=bool(spec.note))
    previous = getattr(ax, '_figurestead_direct_labels', None)
    if previous is not None:
        previous.remove()
    style_axes(ax, theme, profile, spec, panel_surface=presentation.panel_surface if presentation else False, frame=presentation.frame if presentation else False)
    identity_lines = []
    for series_index, y, label, rhythm in zip(slots, ys, labels, resolved_rhythms):
        selected = line_marker_indices(y, marker_stride)
        color = theme.series[series_index % len(theme.series)]
        draw_x, draw_y = monotone_curve(x, y) if presentation and presentation.curve == "monotone" else (x, y)
        width = presentation.line_width if presentation else 1.45
        if presentation:
            ax.plot(draw_x, draw_y, color=color, linewidth=width + 3.2, alpha=0.13, zorder=2.6)
        if presentation:
            path, = ax.plot(draw_x, draw_y, color=color, linewidth=width, alpha=0.92, label=label, zorder=3)
        else:
            path = IdentityLine(draw_x, draw_y, color=color, linewidth=width,
                                alpha=0.88, label=label, zorder=3, **rhythm)
            ax.add_line(path)
        authored_label(path, label)
        identity_lines.append(path)
        if theme.series_edges:
            path.set_path_effects([pe.Stroke(linewidth=width + 1.45, foreground=theme.series_edges[series_index % len(theme.series_edges)], alpha=0.75), pe.Normal()])
        if presentation:
            marker = presentation.series_markers[series_index % len(presentation.series_markers)]
            edge = theme.series_edges[series_index % len(theme.series_edges)] if theme.series_edges else color
            ax.scatter(x, y, s=40 * presentation.marker_scale, marker=marker, facecolors=theme.panel,
                       edgecolors=edge, linewidths=2.1, alpha=0.9, zorder=4)
            ax.scatter(x, y, s=26 * presentation.marker_scale, marker=marker, facecolors="none",
                       edgecolors=color, linewidths=1.2, alpha=0.96, zorder=4.2)
        else:
            marker, size = LINE_IDENTITIES[series_index % len(LINE_IDENTITIES)]
            # Explicitly retain the renderer's round default: Matplotlib 3.7's
            # collection getter cannot read an unset join style.
            points = ax.scatter(x[selected], y[selected], s=size ** 2, marker=marker, facecolors="none",
                                edgecolors=color, linewidths=1., alpha=1., zorder=4, joinstyle="round")
            if theme.series_edges:
                points.set_path_effects([pe.Stroke(linewidth=2.1, foreground=theme.series_edges[series_index % len(theme.series_edges)]), pe.Normal()])
            path.identity_marker, path.identity_points = marker, points
            path.identity_stride = marker_stride
            path.identity_edge_width = 1.45 if theme.series_edges else 0.
    # Appended calls share one ordinary legend. Count eligible axes artists,
    # not just this call's rows; anonymous point layers opt out explicitly.
    # Explicit underscore labels are literal, unlike anonymous support artists.
    if len(ys) > 1 or len(legend_entries(ax)[0]) > 1:
        style_legend(ax, theme, location=presentation.legend_location if presentation else "best",
                     handler_map={IdentityLine: IdentityLegend()})
    if focus is not None:
        draw_focus_annotation(ax, focus, theme)
    add_note(ax, spec, theme)
    if direct_labels:
        from ._direct_labels import DirectLabels
        DirectLabels(ax, identity_lines, labels, slots, theme, unsupported=presentation is not None or focus is not None)
    return fig, ax


_HISTOGRAM_STATS = ("count", "fraction")
_FRACTION_Y_LABEL = "Fraction of all observations per bin"


def _histogram_fraction_disclosure(rows) -> str:
    """One measured-note line per dataset with observations outside the bins."""
    return "\n".join(
        f"{label}: {excluded} of {total} observations are outside the bin intervals; "
        f"the median still uses all {total} observations."
        for label, excluded, total in rows
    )


def _counting_edges(data, bins, validated, use_shared_edges):
    """Edges that decide bin membership, before any renderer conversion."""
    if use_shared_edges or np.ndim(bins) > 0:
        return validated
    return np.histogram_bin_edges(data, bins=bins)


def _renderer_edges(edges):
    """Float coordinates for edges whose membership is already fixed.

    Distinct edges that fall on one binary64 value cannot show the interval.
    That request is rejected by the caller before axes are created or changed.
    """
    rendered = np.array(edges, dtype=float, copy=True)
    if (rendered.ndim != 1 or rendered.size < 2 or not np.all(np.isfinite(rendered))
            or np.any(np.diff(rendered) <= 0)):
        raise _input_error(
            "histogram.bins",
            "edges cannot be rendered as strictly increasing coordinates",
        )
    return rendered


def _draw_fraction_polygon(ax, edges, heights, *, color, label):
    """Add one step-filled polygon at ``count / n`` without relimiting.

    ``edges`` are renderer coordinates. ``heights`` are the integer counts
    divided by the original dataset size. ``Axes.fill`` unions the polygon
    into the existing data limits and leaves caller collections in place.
    """
    bins = np.asarray(edges, dtype=float)
    top = np.asarray(heights, dtype=float)
    x = np.zeros(4 * len(bins) - 3)
    y = np.zeros(4 * len(bins) - 3)
    x[0:2 * len(bins) - 1:2], x[1:2 * len(bins) - 1:2] = bins, bins[:-1]
    x[2 * len(bins) - 1:] = x[1:2 * len(bins) - 1][::-1]
    y[1:2 * len(bins) - 1:2] = y[2:2 * len(bins):2] = top
    y[0] = y[-1]
    polygon, = ax.fill(
        x[:-1], y[:-1], closed=True, facecolor=color, edgecolor=color,
        linewidth=1.0, alpha=0.15, label=label, zorder=3,
    )
    polygon.sticky_edges.y.append(0)
    return polygon


def histogram(values, *, labels=None, bins=20, shared_bins=False, stat="count",
              spec=None, theme="slipware", profile="deep_scope", ax=None):
    """Draw finite distributions.

    A flat numeric sequence is one dataset. A nested sequence contains one
    one-dimensional dataset per entry. Supplied labels must match that count.
    A set or frozenset, including a subclass, is rejected.
    ``labels=["Measured", "Projected"]`` names the datasets in that written
    order.
    Multi-dataset median rules inherit dataset color; the paired legend reports
    dataset labels and median values. Coincident medians are not displaced.
    A single dataset retains summary_core and its existing legend behavior.
    Explicit bin edges exclude observations outside their intervals from the
    bars, with a UserWarning per affected dataset. Medians still use each full
    dataset.

    ``stat="count"`` is the default: bar heights are raw observation counts.
    ``stat="fraction"`` divides each of those counts by the full size of that
    dataset, including observations outside explicit edges. Shared versus
    separate intervals stay under ``shared_bins``. Automatic edges are resolved
    before that division. Explicit edges keep the precision that decided
    membership, and the bars are drawn from those counts at the normalized
    heights so artists already on an autoscaled axes stay inside the view.
    Edges that do not stay strictly increasing in renderer coordinates are
    rejected before axes are created or changed. Heights are fractions per
    interval, including when the intervals have unequal width; the bar area
    is not a probability.

    ``shared_bins`` defaults to False. A scalar bin request is then resolved
    for each dataset. ``shared_bins=True`` resolves every scalar request NumPy
    accepts, including a boolean count, once on the pooled observations and
    draws every dataset with those exact edges. Explicit edges already name
    common intervals and keep their current counts, exclusions, and warnings.
    """
    if not isinstance(shared_bins, bool):
        raise _input_error("histogram.shared_bins", "must be boolean")
    if type(stat) is not str or stat not in _HISTOGRAM_STATS:
        raise _input_error("histogram.stat", "must be 'count' or 'fraction'")
    datasets = _histogram_datasets(values)
    labels = ([f"series {index + 1}" for index in range(len(datasets))]
              if labels is None else _metadata(labels, path="histogram.labels", expected=len(datasets)))
    edges = _validate_bins(datasets, bins)
    # Classification follows successful validation. A scalar request has no
    # edge axis; NumPy accepts True as one bin. Explicit edges stay as given.
    use_shared_edges = shared_bins and np.ndim(bins) == 0
    # Membership is fixed before any float conversion. An unrenderable
    # boundary fails here, before exclusion warnings or axes allocation.
    fraction_plan = []
    if stat == "fraction":
        for data in datasets:
            counting = _counting_edges(data, bins, edges, use_shared_edges)
            rendered = _renderer_edges(counting)
            counts = np.histogram(data, bins=counting)[0]
            fraction_plan.append((rendered, counts))
    excluded_rows = []
    if np.ndim(bins) > 0:
        # Preflight before allocating or styling axes, including when a caller
        # promotes warnings to errors. NumPy owns the inclusive final edge.
        for index, (data, label) in enumerate(zip(datasets, labels)):
            total = int(data.size)
            excluded = total - int(np.histogram(data, bins=edges)[0].sum())
            if excluded:
                warnings.warn(
                    f"histogram.values[{index}] ({label!r}): {excluded} of "
                    f"{total} observations are outside the supplied bin "
                    f"intervals and excluded from counts; the median still uses "
                    f"all {total} observations.",
                    UserWarning,
                    stacklevel=2,
                )
                excluded_rows.append((label, excluded, total))
    spec = spec or PlotSpec("Distribution")
    # The caller's PlotSpec stays unchanged. Fraction disclosure is appended
    # to the measured note; an authored note remains the prefix.
    drawing = spec
    if stat == "fraction":
        if drawing.ylabel == "":
            drawing = replace(drawing, ylabel=_FRACTION_Y_LABEL)
        if excluded_rows:
            disclosure = _histogram_fraction_disclosure(excluded_rows)
            note = f"{drawing.note}\n{disclosure}" if drawing.note else disclosure
            drawing = replace(drawing, note=note)
    theme, profile = resolve(theme, profile)
    fig, ax = ensure_axes(ax, note=bool(drawing.note))
    style_axes(ax, theme, profile, drawing)
    multiple = len(datasets) > 1
    pairs, medians = [], []
    fraction_bodies = []
    for index, (data, label, color) in enumerate(zip(datasets, labels, series_colors(theme))):
        if stat == "fraction":
            rendered, counts = fraction_plan[index]
            heights = np.asarray(counts, dtype=float) / float(data.size)
            patch = _draw_fraction_polygon(ax, rendered, heights, color=color, label=label)
            fraction_bodies.append((data, color, patch))
            authored_label(patch, label)
            continue
        draw_bins = edges.copy() if use_shared_edges else bins
        _, _, patches = ax.hist(data, bins=draw_bins, histtype="stepfilled", color=color, alpha=0.15,
                                edgecolor=color, linewidth=1.0, label=label, zorder=3)
        authored_label(patches[0], label)
        median = np.median(data)
        rule = ax.axvline(median, color=color if multiple else theme.summary_core, linewidth=1.1,
                          alpha=0.85, zorder=4)
        if multiple:
            pairs.append((patches[0], rule))
            medians.append(median)
    if stat == "fraction":
        # Median rules use a blended transform, so they are drawn after the
        # bars and do not set the data range. Extending the existing limits
        # keeps caller collections; relim would discard them on Matplotlib 3.7.
        if ax.get_autoscalex_on() or ax.get_autoscaley_on():
            for _, _, patch in fraction_bodies:
                ax.update_datalim(patch.get_xy())
            ax.autoscale_view(scalex=ax.get_autoscalex_on(), scaley=ax.get_autoscaley_on())
        for data, color, patch in fraction_bodies:
            median = np.median(data)
            rule = ax.axvline(median, color=color if multiple else theme.summary_core, linewidth=1.1,
                              alpha=0.85, zorder=4)
            if multiple:
                pairs.append((patch, rule))
                medians.append(median)
    if multiple:
        histogram_legend(ax, theme, pairs, labels, medians)
    add_note(ax, drawing, theme)
    return fig, ax


_ECDF_Y_LABEL = "Cumulative fraction of observations"
_LINE_RHYTHMS = {"solid": "-", "dash": "--", "dot": ":", "dash-dot": "-."}


def _ecdf_identity(count, series_slots, series_keys, line_styles):
    """Row-aligned color slots and keyed rhythm, validated before any axes."""
    if _masked_entry_count(series_slots) is not None:
        raise _input_error("ecdf.series_slots", "masked arrays are not currently supported")
    if series_slots is None:
        slots = list(range(count))
    else:
        slots = _ordered_ecdf_rows(series_slots, path="ecdf.series_slots", expected=count)
    for index, slot in enumerate(slots):
        if isinstance(slot, (bool, np.bool_)) or not isinstance(slot, (int, np.integer)) or slot < 0:
            raise _input_error(f"ecdf.series_slots[{index}]", "must be a nonnegative integer (not boolean)")
    slots = [int(slot) for slot in slots]
    if series_keys is None:
        keys = None
    else:
        keys = _ordered_ecdf_rows(series_keys, path="ecdf.series_keys", expected=count)
        if any(not isinstance(key, str) or not key.strip() for key in keys):
            raise _input_error(
                "ecdf.series_keys",
                "must contain unique nonblank strings; keys address rhythm, not color slots",
            )
        if len(set(keys)) != len(keys):
            raise _input_error("ecdf.series_keys", "must be unique")
    if line_styles is not None and keys is None:
        raise _input_error(
            "ecdf.line_styles",
            "requires series_keys; slots carry color identity, keys address rhythm",
        )
    if line_styles is not None:
        if not isinstance(line_styles, Mapping):
            raise _input_error("ecdf.line_styles", "must be a mapping from series keys to named rhythms")
        for key, style in line_styles.items():
            if not isinstance(key, str) or not key.strip():
                raise _input_error("ecdf.line_styles", "keys must be nonblank strings")
            if not isinstance(style, str) or style not in _LINE_RHYTHMS:
                raise _input_error("ecdf.line_styles", "styles must be solid, dash, dot or dash-dot")
    if keys is None:
        linestyles = ["-"] * count
    else:
        linestyles = [_LINE_RHYTHMS[(line_styles or {}).get(key, "solid")] for key in keys]
    return slots, linestyles


def ecdf(values, *, labels=None, series_slots=None, series_keys=None, line_styles=None,
         spec=None, theme="slipware", profile="deep_scope", ax=None):
    """Draw a right-continuous empirical CDF of one or more finite datasets.

    Structural admission matches ``histogram``: a flat numeric sequence is one
    dataset, a nested sequence contains independently sized one-dimensional
    datasets, and a two-dimensional array uses each row. Every supplied x
    value must also convert exactly to a finite binary64 plotting coordinate.
    ``2**53 + 1`` is rejected. Exactly representable large integers stay
    admitted. Original scalars are checked before a mixed list is coerced and
    before pooled endpoints are computed. Every observation contributes.
    Tied values share one jump of size ``count / n``, where ``n`` is that
    dataset's own sample size. ``[1, 1, 3, 6]`` jumps to 0.5 at 1, 0.75 at 3,
    and 1 at 6. ``[4]`` is one full-height jump at 4. ``[4, 4, 4]`` has the
    same cumulative geometry and keeps sample size 3. A dataset whose observed
    range is shorter than the pooled span keeps a zero plateau left of its
    first observation and a one plateau right of its last. Constant and
    singleton samples do not gain extra observed values.

    The stroke is a marker-free orthogonal step. ``series_slots`` are
    row-aligned nonnegative integers selecting theme colors. ``series_keys``
    are unique nonblank strings aligned with those rows, and ``line_styles``
    maps keys to solid, dash, dot, or dash-dot.     ``labels``, ``series_slots``,
    and ``series_keys`` must be a list, tuple, or one-dimensional array.
    Sets, frozensets, mappings, and iterators are rejected before they are
    read, so row attribution cannot follow hash order. ``line_styles`` stays
    a keyed mapping. Labels are display text.
    An omitted y-axis label is "Cumulative fraction of observations"; a
    non-empty ``PlotSpec.ylabel`` is kept. The caller's ``PlotSpec`` is not
    modified. Invalid data and metadata are rejected before caller-owned axes
    are created or changed.

    There is no density mode, interpolation, smoothing, jitter, downsampling,
    truncation, or automatic median or quantile annotation. The exported path
    keeps every horizontal and vertical segment, with simplification disabled
    on that stroke.
    """
    datasets = _distribution_datasets(values, path="ecdf.values")
    require_exact_binary64_inputs(values, datasets)
    labels = ([f"series {index + 1}" for index in range(len(datasets))]
              if labels is None else _ordered_ecdf_rows(labels, path="ecdf.labels", expected=len(datasets)))
    slots, linestyles = _ecdf_identity(len(datasets), series_slots, series_keys, line_styles)
    spec = spec or PlotSpec("Empirical CDF")
    drawing = spec if spec.ylabel != "" else replace(spec, ylabel=_ECDF_Y_LABEL)
    theme, profile = resolve(theme, profile)
    try:
        rows = [exact_coordinate_array(data) for data in datasets]
    except ValueError as exc:
        raise _input_error("ecdf.values", str(exc)) from exc
    left = min(float(np.min(row)) for row in rows)
    right = max(float(np.max(row)) for row in rows)
    fig, ax = ensure_axes(ax, note=bool(drawing.note))
    style_axes(ax, theme, profile, drawing)
    for data, label, slot, linestyle in zip(rows, labels, slots, linestyles):
        vertices, jumps_x, jumps_f = ecdf_vertices(data, left, right)
        color = theme.series[slot % len(theme.series)]
        step = EcdfStep(
            vertices[:, 0], vertices[:, 1], color=color, linewidth=1.45,
            alpha=0.88, linestyle=linestyle, label=label, zorder=3,
        )
        step.ecdf_sample_size = int(data.size)
        step.ecdf_jumps_x = jumps_x
        step.ecdf_jumps_f = jumps_f
        step.ecdf_vertices = vertices
        ax.add_line(step)
        authored_label(step, label)
        if theme.series_edges:
            edge = theme.series_edges[slot % len(theme.series_edges)]
            step.set_path_effects([
                pe.Stroke(linewidth=1.45 + 1.45, foreground=edge, alpha=0.75),
                pe.Normal(),
            ])
    # add_line records the stroke in dataLim but does not refresh the view.
    # Autoscale only while the caller left it on, and do not relim: Matplotlib
    # 3.7 relim would drop caller collections such as scatter.
    if ax.get_autoscalex_on() or ax.get_autoscaley_on():
        ax.autoscale_view(scalex=ax.get_autoscalex_on(), scaley=ax.get_autoscaley_on())
    if len(datasets) > 1 or len(legend_entries(ax)[0]) > 1:
        style_legend(ax, theme, handler_map={EcdfStep: EcdfStepLegend()})
    add_note(ax, drawing, theme)
    return fig, ax


def heatmap(matrix, *, xlabels=None, ylabels=None, spec=None,
            theme="slipware", profile="deep_scope", ax=None):
    """Draw a nonempty finite numeric matrix with optional axis labels.

    ``xlabels`` and ``ylabels`` follow written column and row order. A set or
    frozenset, including a subclass, is rejected before the axes change.
    ``xlabels=["c0", "c1"]`` labels the columns in that order.
    """
    matrix = _numeric_array(matrix, path="heatmap.matrix", dimensions=(2,))
    if xlabels is not None:
        xlabels = _metadata(xlabels, path="heatmap.xlabels", expected=matrix.shape[1])
    if ylabels is not None:
        ylabels = _metadata(ylabels, path="heatmap.ylabels", expected=matrix.shape[0])
    spec = spec or PlotSpec("Heatmap")
    theme, profile = resolve(theme, profile)
    fig, ax = ensure_axes(ax, note=bool(spec.note))
    # Rain is intentionally suppressed on dense color fields; the identity is
    # carried by typography, structure, and the semantic palette instead.
    style_axes(ax, theme, profile, spec, atmosphere=False)
    # Profile gridlines are drawn with the axes, above imshow, and would
    # recolor cell centers. categorical_matrix keeps the same field clear.
    ax.grid(False)
    cmap = sequential_colormap(theme)
    image = ax.imshow(matrix, cmap=cmap, aspect="auto", interpolation="nearest")
    if xlabels is not None:
        ax.set_xticks(range(len(xlabels)), xlabels)
    if ylabels is not None:
        ax.set_yticks(range(len(ylabels)), ylabels)
    cbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.035)
    cbar.outline.set_edgecolor(theme.spine)
    cbar.ax.tick_params(colors=theme.secondary, labelsize=7)
    add_note(ax, spec, theme)
    return fig, ax
