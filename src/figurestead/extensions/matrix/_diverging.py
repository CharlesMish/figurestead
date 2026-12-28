"""Two-sided value mapping for the Python categorical matrix."""

import math

from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
import numpy as np


def diverging_colormap(field):
    # Odd length places the exact light neutral at index 256. The palette
    # does not reverse on dark themes. Low values are always on the clay side.
    return LinearSegmentedColormap.from_list(
        "figurestead_clay_teal",
        ["#742a19", "#b05631", "#cf8054", "#e8af83", "#fff9ed",
         "#79bbb6", "#358382", "#165260", "#092d42"],
        N=513,
    ).with_extremes(bad=field)


class DivergingNorm(TwoSlopeNorm):
    """Map each interval linearly to half the color ramp, including tiny spans.

    TwoSlopeNorm normally uses interpolation slopes. Even for finite bounds
    the forward slope can overflow for a tiny interval, or the inverse slope
    for a large one. Work with unit fractions instead.
    """

    def __init__(self, domain, center):
        lo, hi = domain
        if not lo < center < hi:
            raise ValueError("diverging_center must be a finite number strictly inside data.valueScale.domain")
        if not math.isfinite(center - lo) or not math.isfinite(hi - center):
            raise ValueError("diverging_center requires finite spans on both sides of the center")
        super().__init__(vcenter=center, vmin=lo, vmax=hi)

    def __call__(self, value, clip=None):
        values, scalar = self.process_value(value)
        self.autoscale_None(values)
        x = np.asarray(values.data, dtype=float)
        above = x >= self.vcenter
        start = np.where(above, self.vcenter, self.vmin)
        end = np.where(above, self.vmax, self.vcenter)
        with np.errstate(under="ignore"):
            result = ((x - start) / (end - start) + above) * .5
        result = np.ma.array(result, mask=np.ma.getmask(values))
        return result[0] if scalar else result

    def inverse(self, value):
        if not self.scaled():
            raise ValueError("Cannot invert a scale without finite limits")
        unit = np.asarray(value, dtype=float)
        above = unit >= .5
        start = np.where(above, self.vcenter, self.vmin)
        end = np.where(above, self.vmax, self.vcenter)
        weight = unit * 2 - above
        # Interpolate from the nearer bound. This also returns authored
        # endpoints exactly when subtracting them would lose small terms.
        with np.errstate(under="ignore"):
            return np.where(weight <= .5, start + (end - start) * weight,
                            end - (end - start) * (1 - weight))
