"""Backend-neutral-ish visual primitives for the Matplotlib adapter."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import cycle
from typing import Iterable

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np

from .profiles import PROFILES, Profile, get_profile
from .themes import Theme, get_theme
from ._text_bounds import TextBounds
from ._legend import legend_entries, legend_handlers, literal_legend


GLYPHS = np.array(list("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ<>[]{}|+-=αβγδε∑∫≈≠±∞"))

# Only these immutable shipped profiles opt into their fonts' regular face.
# The named 400-equivalent also works with older SVG text backends.
# Custom Profile instances (including same-key/family copies or registry
# replacements) retain the existing medium request; no family-wide coercion.
_REGULAR_TITLE_PROFILES = tuple(
    PROFILES[key] for key in ("deep_scope", "instrument", "monograph")
)


@dataclass(frozen=True)
class PlotSpec:
    title: str
    subtitle: str = ""
    xlabel: str = ""
    ylabel: str = ""
    note: str = ""
    signature: str = "figurestead"


def resolve(theme="slipware", profile="deep_scope") -> tuple[Theme, Profile]:
    return get_theme(theme), get_profile(profile)


def ensure_axes(ax=None, *, figsize=(8.4, 5.2), note=False):
    if ax is None:
        fig, ax = plt.subplots(figsize=figsize, dpi=120)
        # Reserve a bounded footer only on figures we create. This allocation
        # precedes direct-label planning and never changes caller-owned axes.
        # Layout engines instead allocate from the note's measured tight bounds.
        if note and fig.get_layout_engine() is None:
            fig.subplots_adjust(bottom=max(fig.subplotpars.bottom, 0.18))
    else:
        fig = ax.figure
    return fig, ax


def style_axes(ax, theme: Theme, profile: Profile, spec: PlotSpec, *, atmosphere=False, panel_surface=False, frame=False):
    fig = ax.figure
    fig.patch.set_facecolor(theme.field)
    ax.set_facecolor(theme.panel if panel_surface else theme.field)

    for side in ("top", "right"):
        ax.spines[side].set_visible(frame)
        ax.spines[side].set_alpha(0.48)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(theme.spine)
        ax.spines[side].set_linewidth(0.7)
    if frame:
        for side in ("top", "right"):
            ax.spines[side].set_color(theme.spine)
            ax.spines[side].set_linewidth(0.7)

    ax.tick_params(colors=theme.secondary, labelsize=8)
    ax.xaxis.label.set_color(theme.label)
    ax.yaxis.label.set_color(theme.label)
    ax.set_xlabel(spec.xlabel, fontsize=9)
    ax.set_ylabel(spec.ylabel, fontsize=9)
    ax.set_axisbelow(True)

    if profile.grid_x:
        ax.grid(axis="x", color=theme.grid, alpha=profile.grid_alpha * 0.55, linewidth=0.45)
    if profile.grid_y:
        ax.grid(axis="y", color=theme.grid, alpha=profile.grid_alpha, linewidth=0.45)

    title = spec.title.upper() if profile.uppercase_title else spec.title
    title_artist = ax.set_title(title, loc="left", color=theme.primary, fontsize=10.5,
                                fontfamily=profile.title_family,
                                fontweight="normal" if any(profile is shipped for shipped in _REGULAR_TITLE_PROFILES) else "medium",
                                pad=18)
    if not any(isinstance(a, TextBounds) for a in ax.artists):
        TextBounds(ax, title_artist)
    if theme.primary_edge:
        title_artist.set_path_effects([pe.Stroke(linewidth=1.4, foreground=theme.primary_edge), pe.Normal()])
    if spec.subtitle:
        subtitle_artist = ax.text(0.0, 1.015, spec.subtitle, transform=ax.transAxes,
                ha="left", va="bottom", color=theme.secondary, fontsize=7.1,
                fontfamily="DejaVu Sans Mono", style="italic")
        from ._subtitle import SubtitleLayout
        SubtitleLayout(ax, subtitle_artist, title_artist)
    from ._signature import SignatureText
    for text in list(ax.texts):
        if isinstance(text, SignatureText):
            text.remove()
    if spec.signature:
        SignatureText(ax, spec.signature, left=panel_surface,
                      color=theme.faint, fontsize=5.4,
                      fontfamily="DejaVu Sans Mono", zorder=20)
    if atmosphere and profile.rain_density:
        add_matrix_texture(ax, theme, profile)


def add_matrix_texture(ax, theme: Theme, profile: Profile, *, seed=99):
    """Add static ambient glyphs in axes coordinates behind the evidence."""
    rng = np.random.default_rng(seed)
    for _ in range(profile.rain_density):
        x = rng.uniform(0.01, 0.99)
        head = rng.uniform(0.02, 1.08)
        length = int(rng.integers(3, 9))
        spacing = rng.uniform(0.035, 0.065)
        for index in range(length):
            y = head - index * spacing
            if not 0.0 <= y <= 1.0:
                continue
            fade = max(0.05, 1.0 - index / length)
            alpha = profile.rain_alpha * fade * rng.uniform(0.55, 1.0)
            color = theme.summary_core if index == 0 else theme.primary
            ax.text(x, y, str(rng.choice(GLYPHS)), transform=ax.transAxes,
                    ha="center", va="center", color=color, alpha=alpha,
                    fontsize=5.3, fontfamily="DejaVu Sans Mono", zorder=-5,
                    clip_on=True)


def series_colors(theme: Theme) -> Iterable[str]:
    return cycle(theme.series)


def series_edge(theme: Theme, color: str) -> str | None:
    if not theme.series_edges:
        return None
    try:
        return theme.series_edges[theme.series.index(color)]
    except ValueError:
        return None


class _OmittedEdge:
    """Sentinel: resolve the theme edge from the color, as unslotted points do."""


_OMITTED_EDGE = _OmittedEdge()


def _point_glow_alpha(profile: Profile, marker_alpha):
    """Scale the fixed 0.055 glow when primary opacity is overridden.

    Callers ask for this only when the treatment actually draws a glow.
    Omitted opacity keeps 0.055. Zero primary opacity suppresses the glow.
    A matching override keeps 0.055, and other in-range ratios keep
    ``0.055 * authored / profile``. The derived value is saturated at 1:
    a faint profile must not ask Matplotlib for an opacity above that.
    The comparison is made before the division so a tiny positive profile
    opacity cannot overflow.
    """
    if marker_alpha is None:
        return 0.055
    if marker_alpha == 0:
        return 0.0
    baseline = profile.marker_alpha
    if not baseline:
        return 0.055
    # 0.055 * authored / baseline >= 1 exactly when baseline <= 0.055 * authored.
    # Decide that without dividing, then use the original product only below 1.
    if baseline > 0 and baseline <= 0.055 * marker_alpha:
        return 1.0
    glow = 0.055 * (marker_alpha / baseline)
    if glow > 1.0:
        return 1.0
    return glow


def draw_points(ax, x, y, *, color, theme: Theme, profile: Profile, label=None,
                marker=None, resolved_edge=_OMITTED_EDGE,
                marker_size=None, marker_alpha=None, layer_zorder=None):
    """Draw one point series with the profile's ring/core or filled treatment.

    ``marker=None`` keeps Matplotlib's circle. An explicit marker is applied to
    every layer of the same profile treatment, including a ring's core. The
    omitted edge still follows ``series_edge``. A resolved edge, including
    None, is the slot's theme edge and is drawn only where this profile already
    draws one: the ring/core halo. Filled marks keep their field edge.

    ``marker_size`` and ``marker_alpha`` replace the profile primary area and
    opacity. Ring, backing, core, and glow keep the same area ratios. Support
    opacities stay on the same fractions of the primary opacity, and the glow
    follows ``_point_glow_alpha``. Omitting both arguments keeps the profile
    treatment, including the fixed glow alpha of 0.055.

    ``layer_zorder`` optionally replaces the fixed depths of this series.
    Omission keeps glow at 2, theme edge at 2.8, the primary mark at 3, and
    the core at 4. Keys are ``glow``, ``edge``, ``primary``, and ``core``.
    """
    x = np.asarray(x)
    y = np.asarray(y)
    size = profile.marker_size if marker_size is None else marker_size
    alpha = profile.marker_alpha if marker_alpha is None else marker_alpha
    placed = {} if marker is None else {"marker": marker}
    if layer_zorder is None:
        glow_z, edge_z, primary_z, core_z = 2, 2.8, 3, 4
    else:
        glow_z = layer_zorder["glow"]
        edge_z = layer_zorder["edge"]
        primary_z = layer_zorder["primary"]
        core_z = layer_zorder["core"]
    if profile.marker == "ring_core":
        edge = series_edge(theme, color) if resolved_edge is _OMITTED_EDGE else resolved_edge
        if edge:
            ax.scatter(x, y, s=size * 1.18, facecolors="none",
                       edgecolors=edge, linewidths=max(1.5, profile.edge_width + 0.7),
                       alpha=alpha * 0.75, zorder=edge_z, **placed)
        if profile.point_glow:
            ax.scatter(x, y, s=size * 1.75, facecolors="none",
                       edgecolors=color, linewidths=1.8,
                       alpha=_point_glow_alpha(profile, marker_alpha), zorder=glow_z, **placed)
        points = ax.scatter(x, y, s=size, facecolors="none",
                   edgecolors=color, linewidths=profile.edge_width,
                   alpha=alpha, label=label, zorder=primary_z, **placed)
        ax.scatter(x, y, s=size * profile.core_fraction,
                   c=color, edgecolors="none", alpha=alpha * 0.58,
                   zorder=core_z, **placed)
        recorded_edge = None if resolved_edge is _OMITTED_EDGE else edge
    else:
        points = ax.scatter(x, y, s=size, c=color,
                   edgecolors=theme.field if profile.edge_width else "none",
                   linewidths=profile.edge_width, alpha=alpha,
                   label=label, zorder=primary_z, **placed)
        recorded_edge = None
    if resolved_edge is not _OMITTED_EDGE or marker_size is not None or marker_alpha is not None:
        # Legend glyphs read this from the labelled artist. Support layers stay
        # unlabelled. Absence of the attribute means the unslotted circle path
        # with the profile area and opacity. Size and alpha keys are present
        # only when this call overrode them; the collection itself carries the
        # resolved area and opacity into the ordinary legend handler.
        treatment = {
            "marker": "o" if marker is None else marker,
            "color": color,
            "edge": recorded_edge if resolved_edge is not _OMITTED_EDGE else None,
            "ring_core": profile.marker == "ring_core",
        }
        if marker_size is not None:
            treatment["size"] = float(size)
        if marker_alpha is not None:
            treatment["alpha"] = float(alpha)
        points._figurestead_point_treatment = treatment
    return points


def draw_summary_line(ax, x0, x1, y, *, theme: Theme, profile: Profile):
    if profile.summary_glow:
        ax.plot([x0, x1], [y, y], color=theme.primary, linewidth=5.0,
                alpha=0.16, solid_capstyle="butt", zorder=5)
    if theme.summary_edge:
        ax.plot([x0, x1], [y, y], color=theme.summary_edge, linewidth=2.7,
                alpha=0.8, solid_capstyle="butt", zorder=5.5)
    ax.plot([x0, x1], [y, y], color=theme.summary_core, linewidth=1.55,
            alpha=0.96, solid_capstyle="butt", zorder=6)


def style_legend(ax, theme: Theme, *, location="best", handler_map=None):
    handles, labels = legend_entries(ax, handler_map)
    return literal_legend(ax, handles, labels, frameon=False, fontsize=7, labelcolor=theme.label,
                          handletextpad=0.5, borderaxespad=0.3, loc=location,
                          handler_map=legend_handlers(handler_map))


def add_note(ax, spec: PlotSpec, theme: Theme):
    from ._note import NoteText
    # A subsequent plot specification replaces only its managed note. Ordinary
    # caller text, including notes at the same location, retains its ownership.
    for text in list(ax.texts):
        if isinstance(text, NoteText):
            text.remove()
    if spec.note:
        NoteText(ax, spec.note, color=theme.warm, fontsize=6.5,
                 fontfamily="DejaVu Sans Mono", style="italic")
