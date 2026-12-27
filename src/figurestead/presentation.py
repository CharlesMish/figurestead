"""Opt-in presentation poses that compose existing scientific geometry."""

from __future__ import annotations

from dataclasses import dataclass
from copy import deepcopy
from typing import Mapping, Any

import matplotlib.patheffects as pe
import numpy as np
from matplotlib.collections import PathCollection
from matplotlib.markers import MarkerStyle
from matplotlib.transforms import IdentityTransform

from .themes import Theme


@dataclass(frozen=True)
class ScientificPose:
    panel_surface: bool = True
    frame: bool = True
    curve: str = "monotone"
    line_width: float = 2.35
    marker_scale: float = 1.22
    series_markers: tuple[str, ...] = ("o", "s")
    legend_location: str = "lower right"


@dataclass(frozen=True)
class FocusAnnotation:
    """One anchored callout, or open rings on an explicit list of observations.

    The single-point form is ``FocusAnnotation(x, y, label)``. ``offset`` moves
    that label in points. Leave ``observations`` and ``label_position`` unset.

    The list form supplies ``observations`` and ``label_position`` and omits
    ``x`` and ``y``. ``observations`` is the complete set of ring centers, in
    author order and data coordinates. Scatter draws that form only for pairs
    that match an original observation in the same call. A plotted value that
    only rounds onto the focus coordinate is a different observation.
    ``label_position`` is the shared label's data position. The list is not
    inferred from the plotted series, and the label position is not chosen
    for the author.
    """

    x: float | None = None
    y: float | None = None
    label: str | None = None
    offset: tuple[float, float] = (42.0, -22.0)
    observations: tuple[tuple[float, float], ...] | None = None
    label_position: tuple[float, float] | None = None

    def __post_init__(self) -> None:
        listed = self.observations is not None or self.label_position is not None
        if not listed:
            if self.x is None or self.y is None or self.label is None:
                raise TypeError("FocusAnnotation(x, y, label) requires a single-point anchor and a label")
            return
        if self.observations is None:
            raise ValueError("FocusAnnotation.label_position: a label position requires an explicit observation list")
        observations = _explicit_observations(self.observations)
        if self.label_position is None:
            raise ValueError(
                "FocusAnnotation.label_position: an explicit observation list requires an author-chosen label position"
            )
        label_position = _coordinate_pair(self.label_position, "FocusAnnotation.label_position")
        if self.x is not None or self.y is not None:
            raise ValueError(
                "FocusAnnotation.observations: an explicit list marks those observations and no others; omit x and y"
            )
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("FocusAnnotation.label: must be a non-empty string")
        object.__setattr__(self, "observations", observations)
        object.__setattr__(self, "label_position", label_position)


@dataclass(frozen=True)
class EvidenceFocusAnnotation:
    mark_id: str
    label: str
    offset: tuple[float, float] = (42.0, -22.0)


SCIENTIFIC_POSE = ScientificPose()


def apply_scientific_pose(contract: Mapping[str, Any], *, focus: Mapping[str, FocusAnnotation | EvidenceFocusAnnotation] | None = None) -> dict[str, Any]:
    """Clone a portable figure and add the same opt-in pose used by the web renderer."""
    result = deepcopy(dict(contract))
    panels = result.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ValueError("contract.panels must be a non-empty list")
    focus = focus or {}
    known = {str(panel.get("id")) for panel in panels}
    unknown = sorted(set(focus) - known)
    if unknown:
        raise ValueError(f"unknown focus panels: {', '.join(unknown)}")
    for panel in panels:
        presentation = {
            "panelSurface": True, "frame": True, "legend": "auto", "markerScale": 1.22,
            **({"curve": "monotone", "lineWidth": 2.35, "seriesMarkers": ["ring", "square"]} if panel.get("renderer") == "line" else {}),
            **dict(panel.get("presentation", {})),
        }
        panel["presentation"] = presentation
        if panel.get("renderer") == "line":
            panel["encoding"] = {**dict(panel.get("encoding", {})), "interpolation": "monotone"}
        item = focus.get(str(panel.get("id")))
        if item is not None:
            if isinstance(item, FocusAnnotation) and item.observations is not None:
                raise ValueError("FocusAnnotation.observations is supported on scatter only")
            annotation = {"type": "focus", "label": item.label, "dx": item.offset[0], "dy": -item.offset[1]}
            if isinstance(item, EvidenceFocusAnnotation):
                if not item.mark_id.strip():
                    raise ValueError("EvidenceFocusAnnotation.mark_id must be non-empty")
                annotation["anchorId"] = item.mark_id
            else:
                annotation.update({"x": item.x, "y": item.y})
            panel["annotations"] = [*panel.get("annotations", []), annotation]
    return result


def apply_evidence_pose(contract: Mapping[str, Any], *, focus: Mapping[str, EvidenceFocusAnnotation]) -> dict[str, Any]:
    """Apply a pose whose callouts can only target compiled evidence mark IDs."""
    if any(not isinstance(item, EvidenceFocusAnnotation) for item in focus.values()):
        raise TypeError("apply_evidence_pose focus values must be EvidenceFocusAnnotation instances")
    return apply_scientific_pose(contract, focus=focus)


def resolve_pose(pose: ScientificPose | str | None) -> ScientificPose | None:
    if pose is None:
        return None
    if pose == "scientific":
        return SCIENTIFIC_POSE
    if isinstance(pose, ScientificPose):
        return pose
    raise ValueError("pose must be None, 'scientific', or ScientificPose")


def monotone_curve(x, y, *, samples_per_segment: int = 18):
    """Densify strictly increasing samples with shape-preserving cubic Hermite curves."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 2 or len(x) != len(y) or np.any(np.diff(x) <= 0):
        return x, y
    width = np.diff(x)
    delta = np.diff(y) / width
    tangent = np.empty_like(x)
    tangent[0], tangent[-1] = delta[0], delta[-1]
    if len(x) > 2:
        tangent[1:-1] = (delta[:-1] + delta[1:]) / 2
        # A shared derivative at a reversal must suit both adjacent intervals.
        # Magnitude limiting alone cannot repair an opposite-sign derivative.
        reversals = ((delta[:-1] < 0) & (delta[1:] > 0)) | ((delta[:-1] > 0) & (delta[1:] < 0))
        tangent[1:-1][reversals] = 0
    for index, slope in enumerate(delta):
        if slope == 0:
            tangent[index:index + 2] = 0
            continue
        left, right = tangent[index] / slope, tangent[index + 1] / slope
        length = left * left + right * right
        if length > 9:
            scale = 3 / np.sqrt(length)
            tangent[index], tangent[index + 1] = scale * left * slope, scale * right * slope
    curve_x, curve_y = [], []
    for index in range(len(x) - 1):
        t = np.linspace(0, 1, samples_per_segment, endpoint=False)
        h00, h10 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t
        h01, h11 = -2 * t**3 + 3 * t**2, t**3 - t**2
        curve_x.extend(x[index] + width[index] * t)
        curve_y.extend(h00 * y[index] + h10 * width[index] * tangent[index] + h01 * y[index + 1] + h11 * width[index] * tangent[index + 1])
    curve_x.append(x[-1]); curve_y.append(y[-1])
    return np.asarray(curve_x), np.asarray(curve_y)


def _real_coordinate(value, path: str) -> float:
    """Float64 coordinate in the precision the renderer stores.

    Conversion happens before the value is accepted. ``2**53 + 1`` must not
    become ``2**53``, and a long double that overflows to infinity must not
    become an infinite center or offset.
    """
    if isinstance(value, np.ndarray):
        if value.shape != ():
            raise ValueError(f"{path}: must be a finite real number")
        value = value[()]
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ValueError(f"{path}: must be a finite real number")
    try:
        coordinate = np.float64(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{path}: must be a finite real number") from exc
    if not np.isfinite(coordinate):
        raise ValueError(f"{path}: must be a finite real number")
    if isinstance(value, (int, np.integer)) and not isinstance(value, (bool, np.bool_)):
        if int(coordinate) != int(value):
            raise ValueError(f"{path}: must convert exactly to a finite binary64 plotting coordinate")
    elif isinstance(value, np.floating) and type(value)(coordinate) != value:
        raise ValueError(f"{path}: must convert exactly to a finite binary64 plotting coordinate")
    return float(coordinate)


def _coordinate_pair(value, path: str) -> tuple[float, float]:
    if isinstance(value, (str, bytes, bytearray)):
        raise ValueError(f"{path}: must be a pair of finite real numbers")
    if isinstance(value, (set, frozenset)) or isinstance(value, Mapping):
        raise ValueError(f"{path}: must be a pair of finite real numbers")
    if np.ma.isMaskedArray(value):
        raise ValueError(f"{path}: masked arrays are not currently supported")
    if isinstance(value, np.ndarray):
        if value.ndim != 1 or value.shape != (2,) or value.dtype.kind not in "iuf" or not np.isfinite(value).all():
            raise ValueError(f"{path}: must be a pair of finite real numbers")
        value = value.tolist()
    elif isinstance(value, (list, tuple)):
        if len(value) != 2:
            raise ValueError(f"{path}: must be a pair of finite real numbers")
    else:
        raise ValueError(f"{path}: must be a pair of finite real numbers")
    return (_real_coordinate(value[0], f"{path}[0]"), _real_coordinate(value[1], f"{path}[1]"))


def _explicit_observations(value) -> tuple[tuple[float, float], ...]:
    """Read an author-written coordinate list. Do not infer membership or order."""
    path = "FocusAnnotation.observations"
    if isinstance(value, (list, tuple)):
        rows = list(value)
    elif np.ma.isMaskedArray(value):
        raise ValueError(f"{path}: masked arrays are not currently supported")
    elif isinstance(value, np.ndarray):
        if value.ndim != 2 or value.shape[1] != 2:
            raise ValueError(f"{path}: must be a list, tuple, or (n, 2) array of coordinate pairs")
        if value.dtype.kind not in "iuf" or not np.isfinite(value).all():
            raise ValueError(f"{path}: must contain only finite real numbers")
        if value.shape[0] < 1:
            raise ValueError(f"{path}: must contain at least one observation")
        rows = value.tolist()
    elif isinstance(value, (str, bytes, bytearray)):
        raise ValueError(f"{path}: must be a list, tuple, or (n, 2) array of coordinate pairs")
    elif isinstance(value, (set, frozenset)) or isinstance(value, Mapping):
        # Reject before iteration so hash order cannot become the ring sequence.
        raise ValueError(f"{path}: must be an ordered sequence of coordinate pairs")
    else:
        raise ValueError(f"{path}: must be a list, tuple, or (n, 2) array of coordinate pairs")
    if not rows:
        raise ValueError(f"{path}: must contain at least one observation")
    return tuple(_coordinate_pair(row, f"{path}[{index}]") for index, row in enumerate(rows))


def draw_focus_annotation(ax, focus: FocusAnnotation, theme: Theme):
    fill = theme.summary_core
    edge = theme.series_edges[0] if theme.series_edges else (theme.primary_edge or theme.field)
    ax.scatter([focus.x], [focus.y], s=210, facecolors="none", edgecolors=theme.primary,
               linewidths=5.0, alpha=0.13, zorder=7)
    ax.scatter([focus.x], [focus.y], s=115, facecolors=fill, edgecolors=edge,
               linewidths=2.0, zorder=8)
    annotation = ax.annotate(
        focus.label, xy=(focus.x, focus.y), xytext=focus.offset, textcoords="offset points",
        color=fill, fontsize=8.3, fontfamily="DejaVu Sans Mono", fontweight="bold",
        arrowprops={"arrowstyle": "-", "color": fill, "linewidth": 1.25},
        ha="left" if focus.offset[0] >= 0 else "right", va="center", zorder=9,
    )
    annotation._figurestead_focus_label = True
    annotation.set_path_effects([pe.Stroke(linewidth=2.4, foreground=theme.field), pe.Normal()])
    return annotation


def draw_observation_rings(ax, focus: FocusAnnotation, theme: Theme):
    """Open rings at explicit data coordinates and one author-positioned label.

    The diameter is 13 points. The circle marker's raw path is 2 units
    across, so the collection size is applied only after that marker's
    normalization transform. Each center uses the data transform, so a resize
    leaves the ring on its coordinate. ``add_artist`` keeps the ring out of
    the data limits. A collection is ignored by Matplotlib 3.7 relim, and
    ``_in_autoscale`` keeps a later relim from adopting it.
    """
    marker = MarkerStyle("o")
    circle = marker.get_path().transformed(marker.get_transform())
    ring = PathCollection(
        (circle,),
        sizes=(13 ** 2,),
        offsets=list(focus.observations),
        offset_transform=ax.transData,
        zorder=6,
    )
    ring.set_transform(IdentityTransform())
    ring.set_facecolor("none")
    ring.set_edgecolor(theme.primary)
    ring.set_linewidth(1.7)
    ring.set_label("_nolegend_")
    if hasattr(ring, "_in_autoscale"):
        ring._in_autoscale = False
    ring._figurestead_focus_rings = True
    ax.add_artist(ring)
    label = ax.annotate(
        focus.label, focus.label_position, color=theme.primary, fontsize=9.3,
        fontweight="bold", ha="right", va="center", zorder=7,
    )
    label._figurestead_focus_label = True
    return ring, label
