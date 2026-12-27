"""Check Figurestead's visible headings and callouts at paint time."""

from math import isfinite

from matplotlib.artist import Artist
from matplotlib.text import Annotation


def _measuring_only(renderer):
    # A tight save first measures on the original canvas, which may be
    # smaller than the final page. RendererBase._draw_disabled temporarily
    # replaces these distinct drawing operations with the same no-op code.
    # MixedModeRenderer can forward them, so check the active methods.
    # If a backend doesn't match this convention, keep checking its bounds.
    code = getattr(renderer.draw_text, "__code__", None)
    return (code is not None and code is getattr(renderer.draw_path, "__code__", None)
            and code is getattr(renderer.open_group, "__code__", None))


def _check(text, renderer, frame, field, remedy, saving):
    if not text.get_visible() or not text.get_text() or (text.get_animated() and not saving):
        return
    # Matplotlib suppresses off-view annotations and reports a placeholder
    # unit box in place of their actual position.
    if isinstance(text, Annotation) and not text._check_xy(renderer):
        return
    box = text.get_window_extent(renderer)
    # Permit only floating point noise at translated, zero-padding crop edges.
    eps = 1e-7
    edges = [side for side, overrun in (
        ("left", frame.x0 - box.x0), ("right", box.x1 - frame.x1),
        ("bottom", frame.y0 - box.y0), ("top", box.y1 - frame.y1),
    ) if overrun > eps]
    if not all(map(isfinite, box.extents)):
        raise ValueError(f"{field}: non-finite text bounds. Check the position and axis scales.")
    if edges:
        raise ValueError(f"{field}: outside the figure bounds ({', '.join(edges)}). "
                         f"Enlarge the figure, adjust the crop, or {remedy}.")


class TextBounds(Artist):
    """A nonpainting axes child, after title positioning and layout."""

    zorder = 10

    def __init__(self, ax, title):
        super().__init__()
        self.title = title
        self.set_in_layout(False)
        ax.add_artist(self)

    def draw(self, renderer):
        if _measuring_only(renderer):
            self.stale = False
            return
        # Subfigures share their parent's output page.
        figure = self.get_figure()
        while figure.get_figure() not in (None, figure):
            figure = figure.get_figure()
        saving = figure.canvas.is_saving()
        _check(self.title, renderer, figure.bbox, "PlotSpec.title",
               "shorten the title", saving)
        for text in self.axes.texts:
            if getattr(text, "_figurestead_focus_label", False):
                _check(text, renderer, figure.bbox, "FocusAnnotation.label",
                       "move the label inward with offset (one point) or label_position (rings)", saving)
        self.stale = False
