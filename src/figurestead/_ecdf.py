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


def ecdf_vertices(data, left, right):
    """Orthogonal right-continuous vertices and this dataset's own jumps.

    ``F(x)`` is the number of observations at or below ``x`` divided by the
    full sample size. Ties share one jump. ``left`` and ``right`` are pooled
    observed endpoints: a strictly wider span adds a zero plateau on the left
    and a one plateau on the right. Endpoints that already belong to this
    dataset add no extra observed value.
    """
    observed = np.asarray(data, dtype=np.float64)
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
