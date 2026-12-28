"""Check signed matrix values, legends, colorbar coordinates and delivered ink."""

from copy import deepcopy
from decimal import Decimal, localcontext
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import warnings
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
import numpy as np
from PIL import Image

from figurestead import save_figure
from figurestead.extensions.matrix import categorical_matrix
from figurestead.themes import THEMES


def sample(domain=(-2, 4), values=(-2, -1, 0, 2, 4), kind="decimal"):
    cells = [{"x": str(i), "y": "row", "value": v, "label": str(v)}
             for i, v in enumerate(values)]
    return {
        "xCategories": [c["x"] for c in cells],
        "yCategories": ["row"],
        "valueScale": {"domain": list(domain), "format": kind, "label": "Residual"},
        "cells": cells,
    }


def luminance(color):
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
              for v in colors.to_rgb(color)]
    return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722)))


def labels(bar):
    return [t.get_text() for t in bar.ax.get_yticklabels()]


class DivergingMatrixTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_asymmetric_scale_preserves_observations_and_statuses_in_exports(self):
        data = sample()
        data["xCategories"].extend(["missing", "small", "absent"])
        data["cells"].extend([
            {"x": "missing", "y": "row", "status": "missing", "value": None},
            {"x": "small", "y": "row", "status": "insufficient", "value": None},
        ])
        original = deepcopy(data)
        fig, ax = categorical_matrix(data, diverging_center=0)
        image = ax.images[0]
        bar = image.colorbar
        self.assertIs(bar.mappable, image)
        self.assertEqual(bar.ax.get_ylabel(), "Residual")
        self.assertEqual(labels(bar), ["-2", "0", "4"])
        np.testing.assert_array_equal(bar.get_ticks(), [0, .5, 1])
        self.assertEqual([p.get_hatch() for p in ax.patches], [None, "///", None])
        self.assertEqual([t.get_text() for t in ax.get_legend().get_texts()],
                         ["Insufficient sample", "No data"])
        fig.canvas.draw()
        self.assertEqual(image.get_clim(), (-2, 4))
        np.testing.assert_array_equal(image.get_array().mask[0], [False] * 5 + [True] * 3)
        values = [-2, -1, 0, 2, 4]
        unit = [0, .25, .5, .75, 1]
        np.testing.assert_array_equal(image.get_array().data[0, :5], values)
        np.testing.assert_array_equal(image.norm(values), unit)
        np.testing.assert_array_equal(image.norm.inverse(unit), values)
        np.testing.assert_array_equal(image.norm(image.get_array()).mask, image.get_array().mask)
        np.testing.assert_array_equal(bar.solids.get_facecolors(), image.cmap(np.arange(image.cmap.N)))
        with TemporaryDirectory() as tmp, matplotlib.rc_context({"svg.fonttype": "none"}):
            png = save_figure(fig, Path(tmp) / "sample.png", dpi=fig.dpi)
            svg = save_figure(fig, Path(tmp) / "sample.svg")
            with Image.open(png) as im:
                # Sample printed cell interiors, clear of labels and boundaries.
                for i, value in enumerate(unit):
                    x, y = ax.transData.transform((i, -.25))
                    self.assertEqual(im.getpixel((int(x), im.height - 1 - int(y))),
                                     image.cmap(float(value), bytes=True))
            words = set(ET.parse(svg).getroot().itertext())
            self.assertTrue({"Residual", "0", "Insufficient sample", "No data"} <= words)
        self.assertEqual(data, original)

    def test_same_scale_for_constant_and_one_sided_panels(self):
        for values in [[3, 3], [1, 3, 5], [3, 4, 6]]:
            fig, ax = plt.subplots(figsize=(10, 6))
            _, result = categorical_matrix(sample((0, 6), values), ax=ax, diverging_center=2)
            self.assertIs(ax, result)
            fig.canvas.draw()
            image = ax.images[0]
            self.assertEqual(image.get_clim(), (0, 6))
            self.assertEqual(image.norm(3), .625)
            self.assertEqual(labels(image.colorbar), ["0", "2", "6"])
            plt.close(fig)

    def test_diverging_palette_and_text_across_themes(self):
        for theme in THEMES:
            fig, ax = categorical_matrix(sample(), theme=theme, diverging_center=0)
            image = ax.images[0]
            cmap = image.cmap
            self.assertEqual([colors.to_hex(cmap(v)) for v in [0., .5, 1.]],
                             ["#742a19", "#fff9ed", "#092d42"])
            light = np.array([luminance(c) for c in cmap(np.arange(cmap.N))])
            self.assertTrue(np.all(np.diff(light[:257]) > 0))
            self.assertTrue(np.all(np.diff(light[256:]) < 0))
            for text in ax.texts:
                if text.get_text() in {"-2", "-1", "0", "2", "4"}:
                    fill = cmap(image.norm(float(text.get_text())))
                    low, high = sorted((luminance(fill), luminance(text.get_color())))
                    self.assertGreaterEqual((high + .05) / (low + .05), 4.5)
            plt.close(fig)

    def test_percent_ticks_and_owned_colorbar_updates(self):
        with localcontext() as ctx:
            ctx.prec = 2
            fig, ax = categorical_matrix(sample((-.1, .25), [0, .01, .1], "percent"),
                                         diverging_center=.01234)
            image = ax.images[0]
            bar = image.colorbar
            fig.canvas.draw()
            self.assertEqual(labels(bar), ["-10%", "1.234%", "25%"])
            image.set_clim(-.5, 1)
            self.assertEqual(labels(bar), ["-50%", "1.234%", "100%"])
            image.set_cmap("coolwarm")
            self.assertIs(bar.cmap, image.cmap)
            image.set_norm(colors.Normalize(0, 1))
            fig.canvas.draw()
            self.assertIs(bar.norm, image.norm)
            self.assertIs(bar.mappable, image)
            bar.remove()
            self.assertIsNone(image.colorbar)

    def test_extreme_domains_and_unrounded_center(self):
        tiny = math.ulp(0.)
        for lo, mid, hi in [
            (-1e308, 0., 1e308), (-4 * tiny, 0., 4 * tiny),
            (math.nextafter(1., 0.), 1., math.nextafter(1., 2.)),
        ]:
            with warnings.catch_warnings():
                warnings.simplefilter("error", RuntimeWarning)
                raw = [lo, mid, hi]
                data = sample((lo, hi), raw)
                for cell in data["cells"]:
                    cell.pop("label")
                fig, ax = categorical_matrix(data, diverging_center=mid)
                fig.canvas.draw()
                image = ax.images[0]
                np.testing.assert_array_equal(image.norm(raw), [0, .5, 1])
                self.assertEqual([Decimal(t) for t in labels(image.colorbar)],
                                 [Decimal(str(v)) for v in raw])
                if mid == 0:
                    np.testing.assert_array_equal(image.norm([lo / 2, hi / 2]), [.25, .75])
                    np.testing.assert_array_equal(image.norm.inverse([.25, .75]), [lo / 2, hi / 2])
                plt.close(fig)

    def test_invalid_input_fails_before_figure_creation_or_mutation(self):
        fig, ax = plt.subplots()
        before = ax.get_position().bounds
        for center in [True, False, "0", [], -3, -2, 4, np.nan, np.inf, -np.inf]:
            for target in [None, ax]:
                with self.assertRaisesRegex(ValueError, "diverging_center"):
                    categorical_matrix(sample(), diverging_center=center, ax=target)
        with self.assertRaisesRegex(ValueError, "finite spans"):
            categorical_matrix(sample((-1e308, 1e308)), diverging_center=9e307)
        with self.assertRaisesRegex(ValueError, "within"):
            categorical_matrix(sample(values=[-3, 0]), diverging_center=0)
        self.assertEqual(plt.get_fignums(), [fig.number])
        self.assertEqual(fig.axes, [ax])
        self.assertFalse(ax.images)
        self.assertEqual(ax.get_position().bounds, before)

    def test_center_domain_and_cells_must_convert_exactly_before_plotting(self):
        mid = 2 ** 53
        exact = sample((0, 2 * mid), [0, mid, 2 * mid])
        fig, ax = plt.subplots()
        for data, center, field in [
            (exact, mid + 1, "diverging_center"),
            (sample((0, 2 * mid + 1), [mid]), mid, "domain"),
            (sample((-mid - 1, mid), [mid]), 0, "domain"),
            (sample((0, 2 * mid), [mid + 1]), mid, "cells"),
        ]:
            with self.assertRaisesRegex(ValueError, field + ".*exactly"):
                categorical_matrix(data, diverging_center=center, ax=ax)
        self.assertFalse(ax.images)
        self.assertEqual(fig.axes, [ax])
        categorical_matrix(exact, diverging_center=mid, ax=ax)
        self.assertEqual(ax.images[0].norm(mid), .5)

    def test_default_preserves_sequential_mapping(self):
        _, ax = categorical_matrix(sample())
        image = ax.images[0]
        self.assertIs(type(image.norm), colors.Normalize)
        self.assertEqual(image.norm(0), 1 / 3)
        self.assertIs(image.colorbar.norm, image.norm)


if __name__ == "__main__":
    unittest.main()
