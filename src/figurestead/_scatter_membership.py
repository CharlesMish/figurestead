"""An opt-in, JSON-ready companion to a scatter plot's input rows."""

import numpy as np

from .presentation import _real_coordinate
from .plots import _numeric_array


def _column(values, name):
    path = f"scatter_membership.{name}"
    if np.ma.isMaskedArray(values):
        raise ValueError(f"{path}: masked arrays are unsupported")
    if isinstance(values, (list, tuple)) or (isinstance(values, np.ndarray) and values.ndim == 1):
        return values
    raise ValueError(f"{path}: expected an ordered list, tuple or one-dimensional array")


def _text(value, path):
    # NumPy string arrays can drop trailing NULs, merging two series keys.
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise ValueError(f"{path}: expected a nonblank string without NUL characters")
    return str(value)


def scatter_membership(x, y, *, row_ids, series=None) -> list[dict]:
    """Group source rows at exactly equal scatter coordinates in encounter order.

    Supply equal-length ordered columns, unique stable text IDs and optionally
    text series keys. Each location has x, y, count and a list of members with
    zero-based input index, row_id and series (None for anonymous points).
    The table includes singletons. It neither draws nor alters the scatter.
    """
    x, y = _column(x, "x"), _column(y, "y")
    # Match scatter's shape, dtype and mask checks, but keep the original
    # columns for the exact-coordinate test below.
    _numeric_array(x, path="scatter_membership.x", dimensions=(1,))
    _numeric_array(y, path="scatter_membership.y", dimensions=(1,))
    row_ids = _column(row_ids, "row_ids")
    if series is not None:
        series = _column(series, "series")
    if any(len(col) != len(x) for col in (y, row_ids, series) if col is not None):
        raise ValueError("scatter_membership: columns must have equal nonzero lengths")

    locations = {}
    seen = set()
    for i, raw_id in enumerate(row_ids):
        row_id = _text(raw_id, f"scatter_membership.row_ids[{i}]")
        if row_id in seen:
            raise ValueError(f"scatter_membership.row_ids[{i}]: duplicate row ID")
        seen.add(row_id)
        key = None if series is None else _text(series[i], f"scatter_membership.series[{i}]")
        # Inspect original scalars before NumPy can promote a mixed list and
        # round different source measurements to a single binary64 coordinate.
        point = (_real_coordinate(x[i], f"scatter_membership.x[{i}]"),
                 _real_coordinate(y[i], f"scatter_membership.y[{i}]"))
        locations.setdefault(point, []).append({"index": i, "row_id": row_id, "series": key})
    return [{"x": x0, "y": y0, "count": len(members), "members": members}
            for (x0, y0), members in locations.items()]


def _check(actual, expected, path):
    # Plain dict equality would accept a JSON boolean for an index or count.
    if type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            raise ValueError(f"{path}: expected a list of length {len(expected)}")
        for i, (item, reference) in enumerate(zip(actual, expected)):
            _check(item, reference, f"{path}[{i}]")
    elif type(expected) is dict:
        if type(actual) is not dict or actual.keys() != expected.keys():
            raise ValueError(f"{path}: expected fields {', '.join(expected)}")
        for key, reference in expected.items():
            _check(actual[key], reference, f"{path}.{key}")
    elif type(expected) is float and type(actual) is int and actual == expected:
        return  # A JSON reader may decode an integral coordinate as an integer.
    elif type(actual) is not type(expected) or actual != expected:
        raise ValueError(f"{path}: does not match the source")


def validate_scatter_membership(table, x, y, *, row_ids, series=None) -> None:
    """Check a table against trusted original columns, raising ValueError on mismatch.

    Location and member order are part of the contract. A passing table does
    not establish that a particular rendered artifact contains those points.
    """
    expected = scatter_membership(x, y, row_ids=row_ids, series=series)
    _check(table, expected, "scatter_membership.table")
