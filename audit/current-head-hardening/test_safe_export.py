"""Failed renders preserve destinations; successful exports retain savefig behavior."""

import gzip
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.artist import Artist
from matplotlib.text import Annotation
from matplotlib.transforms import Bbox
from PIL import Image

from figurestead import FocusAnnotation, PlotSpec, line, save_figure, scatter
from figurestead import _export


class SafeExportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def tearDown(self):
        plt.close("all")

    def figure(self, *, note="", direct_labels=False):
        return line([0, 1, 2], [[1, 2, 3], [3, 2, 4], [4, 5, 6]],
                    labels=["Control", "Treatment", "Reference"],
                    direct_labels=direct_labels,
                    spec=PlotSpec("Observations", xlabel="Sampling day",
                                  ylabel="Value", note=note, signature=""))

    def assert_complete(self, destination, fmt):
        data = destination.read_bytes()
        if fmt == "svg":
            self.assertEqual(ET.fromstring(data).tag, "{http://www.w3.org/2000/svg}svg")
        else:
            self.assertTrue(data.startswith(b"\x89PNG"))
        return data

    def assert_directory(self, *paths):
        self.assertEqual(set(self.root.iterdir()), set(paths))

    def test_footer_failure_new_existing_and_same_figure_recovery(self):
        # A late footer exception can leave partial vector output in savefig.
        # Exercise genuine note failure, not just a mocked savefig exception.
        for fmt in ("png", "svg"):
            for existing in (False, True):
                with self.subTest(format=fmt, existing=existing):
                    target = self.root / ("observations." + fmt)
                    original = None
                    if existing:
                        good, _ = self.figure()
                        save_figure(good, target)
                        original = self.assert_complete(target, fmt)
                    fig, ax = self.figure(note="Source: station observations; no imputation.")
                    fig.set_size_inches(5, 3.2)
                    fig.subplots_adjust(bottom=.02)
                    position = ax.get_position(original=True).bounds
                    domains = ax.get_xlim(), ax.get_ylim()
                    with self.assertRaisesRegex(ValueError, "PlotSpec.note: insufficient footer space"):
                        save_figure(fig, target)
                    self.assertEqual(target.exists(), existing)
                    if existing:
                        self.assertEqual(target.read_bytes(), original)
                    self.assert_directory(*([target] if existing else []))
                    self.assertEqual(ax.get_position(original=True).bounds, position)
                    self.assertEqual((ax.get_xlim(), ax.get_ylim()), domains)

                    fig.subplots_adjust(bottom=.35)
                    self.assertEqual(save_figure(fig, target), target)
                    recovered = self.assert_complete(target, fmt)
                    if existing:
                        self.assertNotEqual(recovered, original)
                    self.assertEqual((ax.get_xlim(), ax.get_ylim()), domains)
                    self.assert_directory(target)
                    target.unlink()

    def test_vector_only_draw_failure_cannot_be_preflighted_with_agg(self):
        class VectorFailure(Artist):
            def draw(self, renderer):
                if type(renderer).__name__ != "RendererAgg":
                    raise ValueError("synthetic vector-only failure")

        fig, _ = plt.subplots()
        fig.add_artist(VectorFailure())
        fig.canvas.draw()  # This succeeds but does not certify an SVG render.
        target = self.root / "vector.svg"
        with self.assertRaisesRegex(ValueError, "synthetic vector-only failure"):
            save_figure(fig, target)
        self.assert_directory()

    def test_format_inference_matches_matplotlib_paths(self):
        fig, _ = self.figure()
        cases = [
            ("inferred.SVG", {}, "inferred.SVG", "svg"),
            ("default", {}, "default.png", "png"),
            ("trailing.", {}, "trailing.png", "png"),
            ("explicit", {"format": "svg"}, "explicit", "svg"),
            ("mismatch.png", {"format": "svg"}, "mismatch.png", "svg"),
            ("none", {"format": None}, "none.png", "png"),
        ]
        for name, kwargs, actual, fmt in cases:
            with self.subTest(path=name):
                target = save_figure(fig, self.root / name, **kwargs)
                self.assertEqual(target, self.root / actual)
                self.assert_complete(target, fmt)
                target.unlink()
        with matplotlib.rc_context({"savefig.format": "svg"}):
            target = save_figure(fig, self.root / "default-vector")
        self.assertEqual(target, self.root / "default-vector.svg")
        self.assert_complete(target, "svg")
        self.assert_directory(target)

    def test_save_options_and_direct_label_lifecycle_are_preserved(self):
        fig, ax = self.figure(direct_labels=True)
        methods = fig.draw, fig.savefig
        for fmt in ("png", "svg"):
            for crop, transparent in ((None, False), ("tight", False), (None, True)):
                with self.subTest(format=fmt, crop=crop, transparent=transparent):
                    kwargs = dict(format=fmt, dpi=170, transparent=transparent,
                                  bbox_inches=crop, pad_inches=.25)
                    if fmt == "svg":
                        kwargs["metadata"] = {"Date": None}
                    expected = io.BytesIO()
                    with matplotlib.rc_context({"svg.hashsalt": "safe-export-test"}):
                        fig.savefig(expected, **kwargs)
                        target = save_figure(fig, self.root / ("direct." + fmt), **kwargs)
                    self.assertEqual(target.read_bytes(), expected.getvalue())
                    self.assertEqual(ax._figurestead_direct_labels.result["status"],
                                     "fallback" if crop or transparent else "placed")
                    self.assertFalse(ax._figurestead_direct_labels.export_unsupported)
                    self.assertEqual((fig.draw, fig.savefig), methods)
                    target.unlink()
        self.assert_directory()

    def test_partial_write_failure_propagates_and_cleans_temporary(self):
        fig, _ = self.figure()
        target = self.root / "existing.svg"
        save_figure(fig, target)
        original = target.read_bytes()
        error = OSError("simulated output write failure")

        def fail(stream, **kwargs):
            stream.write(b"<svg>partial")
            raise error

        with patch.object(fig, "savefig", side_effect=fail):
            with self.assertRaises(OSError) as raised:
                save_figure(fig, target)
        self.assertIs(raised.exception, error)
        self.assertEqual(target.read_bytes(), original)
        self.assert_directory(target)

    def test_close_failure_does_not_replace_destination(self):
        fig, _ = self.figure()
        target = self.root / "existing.png"
        save_figure(fig, target)
        original = target.read_bytes()
        factory = tempfile.NamedTemporaryFile
        error = OSError("simulated close failure")

        class CloseFailure:
            def __init__(self, **kwargs):
                self.stream = factory(**kwargs)

            def __enter__(self):
                return self.stream.__enter__()

            def __exit__(self, *args):
                self.stream.__exit__(*args)
                raise error

        with patch.object(_export.tempfile, "NamedTemporaryFile", CloseFailure):
            with self.assertRaises(OSError) as raised:
                save_figure(fig, target)
        self.assertIs(raised.exception, error)
        self.assertEqual(target.read_bytes(), original)
        self.assert_directory(target)

    def test_replacement_failure_preserves_existing_file_and_cleans_up(self):
        fig, _ = self.figure()
        target = self.root / "existing.svg"
        save_figure(fig, target)
        original = target.read_bytes()
        error = PermissionError("simulated replacement failure")
        with patch.object(_export.os, "replace", side_effect=error):
            with self.assertRaises(PermissionError) as raised:
                save_figure(fig, target)
        self.assertIs(raised.exception, error)
        self.assertEqual(target.read_bytes(), original)
        self.assert_directory(target)

    def test_bad_format_and_stream_rejection_leave_no_temporary(self):
        fig, _ = self.figure()
        target = self.root / "invalid.badformat"
        with self.assertRaisesRegex(ValueError, "not supported"):
            save_figure(fig, target)
        with self.assertRaises(TypeError):
            save_figure(fig, io.BytesIO())
        with self.assertRaises(FileNotFoundError):
            save_figure(fig, self.root / "missing" / "figure.svg")
        self.assert_directory()

    def test_external_svg_mode_rejects_before_files_or_drawing(self):
        # This is a mode boundary even for vector-only figures: rasterization
        # can create images during drawing, so an artist inventory cannot prove
        # that an SVG will stay a single file.
        fig, _ = self.figure()
        cases = [
            ("output.svg", {}, "png", "output.svg"),
            ("output.SVG", {}, "png", "output.SVG"),
            ("output.svgz", {}, "png", "output.svgz"),
            ("output.SVGZ", {}, "png", "output.SVGZ"),
            ("output.png", {"format": "SvG"}, "png", "output.png"),
            ("output.png", {"format": "SVGZ"}, "png", "output.png"),
            ("output", {}, "svg", "output.svg"),
            ("output", {"format": None}, "svgz", "output.svgz"),
        ]
        unrelated = self.root / ".figurestead-unrelated.tmp.image0.png"
        unrelated.write_bytes(b"another export owns this image")
        for name, kwargs, default, effective in cases:
            for existing in (False, True):
                with self.subTest(name=name, kwargs=kwargs, existing=existing):
                    target = self.root / effective
                    if existing:
                        target.write_bytes(b"previous retained export")
                    before = {path: path.read_bytes() for path in self.root.iterdir()}
                    with matplotlib.rc_context({"svg.image_inline": False,
                                                "savefig.format": default}):
                        with patch.object(_export.tempfile, "NamedTemporaryFile") as stage:
                            with patch.object(fig, "savefig") as render:
                                with self.assertRaisesRegex(ValueError, "svg.image_inline=True"):
                                    save_figure(fig, self.root / name, **kwargs)
                        stage.assert_not_called()
                        render.assert_not_called()
                        self.assertFalse(matplotlib.rcParams["svg.image_inline"])
                    self.assertEqual({path: path.read_bytes() for path in self.root.iterdir()}, before)
                    if existing:
                        target.unlink()

    def test_inline_svg_images_recover_after_external_mode_rejection(self):
        for fmt in ("svg", "svgz"):
            for rasterized in (False, True):
                with self.subTest(format=fmt, rasterized=rasterized):
                    fig, ax = plt.subplots()
                    if rasterized:
                        ax.scatter([0, 1], [1, 0], rasterized=True)
                    else:
                        ax.imshow([[0, 1], [1, 0]])
                    target = self.root / ("image." + fmt)
                    with matplotlib.rc_context({"svg.image_inline": False}):
                        with self.assertRaisesRegex(ValueError, "svg.image_inline=True"):
                            save_figure(fig, target)
                        self.assert_directory()
                        with matplotlib.rc_context({"svg.image_inline": True}):
                            save_figure(fig, target)
                        self.assertFalse(matplotlib.rcParams["svg.image_inline"])
                    data = target.read_bytes()
                    if fmt == "svgz":
                        data = gzip.decompress(data)
                    images = list(ET.fromstring(data).iter("{http://www.w3.org/2000/svg}image"))
                    self.assertTrue(images)
                    for image in images:
                        self.assertTrue(image.attrib["{http://www.w3.org/1999/xlink}href"].startswith(
                            "data:image/png;base64,"))
                    self.assert_directory(target)
                    target.unlink()
                    plt.close(fig)

    def test_inline_svg_late_error_preserves_target_without_image_sidecars(self):
        class LateFailure(Artist):
            def draw(self, renderer):
                raise ValueError("expected late draw failure")

        for fmt in ("svg", "svgz"):
            for existing in (False, True):
                with self.subTest(format=fmt, existing=existing):
                    fig, ax = plt.subplots()
                    ax.imshow([[0, 1], [1, 0]])
                    late = LateFailure()
                    late.set_zorder(100)
                    fig.add_artist(late)
                    target = self.root / ("image." + fmt)
                    if existing:
                        target.write_bytes(b"previous retained export")
                    before = {path: path.read_bytes() for path in self.root.iterdir()}
                    with matplotlib.rc_context({"svg.image_inline": True}):
                        with self.assertRaisesRegex(ValueError, "expected late draw failure"):
                            save_figure(fig, target)
                        self.assertTrue(matplotlib.rcParams["svg.image_inline"])
                    self.assertEqual({path: path.read_bytes() for path in self.root.iterdir()}, before)
                    if existing:
                        target.unlink()
                    plt.close(fig)

    def test_external_svg_setting_does_not_block_other_resolved_formats(self):
        fig, _ = self.figure()
        with matplotlib.rc_context({"svg.image_inline": False, "savefig.format": "svg"}):
            for name, kwargs in (("image.png", {}), ("image.svg", {"format": "png"})):
                target = save_figure(fig, self.root / name, **kwargs)
                self.assert_complete(target, "png")
                self.assert_directory(target)
                self.assertFalse(matplotlib.rcParams["svg.image_inline"])
                target.unlink()


# Reduced cases from the December field studies. Only the endpoint, limits,
# title and figure dimensions matter for these checks.
PRICE = r"2024: \$78/kWh"
WIND = ("Great Falls' 2026 gusts mostly ran below the usual day, "
        "except a few short events led by Sep 2 (36.7 m/s)")


def battery():
    fig, ax = line(
        [1991, 2024], [[9200, 78]], theme="lavender_fog_notebook",
        spec=PlotSpec("Lithium-ion cell prices fell from 1991 to 2024"),
        focus=FocusAnnotation(2024, 78, PRICE),
    )
    ax.set_yscale("log")
    ax.set_ylim(50, 15000)
    ax.set_xlim(1989.5, 2025.5)
    return fig, next(t for t in ax.texts if isinstance(t, Annotation))


def wind():
    fig, ax = plt.subplots(figsize=(10, 7.2))
    fig.subplots_adjust(bottom=0.26)
    line([0, 1, 96], [[11.6, 36.7, 13]], ax=ax,
         spec=PlotSpec(WIND, "Sep 1 to Dec 6, NOAA GHCN-Daily USW00024143"))
    return fig, ax._left_title


CASES = (("focus", battery, PRICE), ("title", wind, WIND))


class ExportIntegrityTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def assert_inside(self, fig, artist, expected):
        fig.canvas.draw()
        self.assertTrue(artist.get_visible())
        self.assertEqual(artist.get_text(), expected)
        box = artist.get_window_extent(fig.canvas.get_renderer())
        self.assertGreater(box.width, 0)
        self.assertGreater(box.height, 0)
        self.assertTrue(fig.bbox.contains(*box.p0))
        self.assertTrue(fig.bbox.contains(*box.p1))

    def test_draw_rechecks_after_resize_and_recovers(self):
        for field, make, expected in CASES:
            with self.subTest(field=field):
                fig, artist = make()
                original = fig.get_size_inches().copy()
                fig.set_size_inches(16, original[1])
                self.assert_inside(fig, artist, expected)
                fig.set_size_inches(original)
                # Layout-only probes must remain available for planning repairs.
                fig.draw_without_rendering()
                with self.assertRaisesRegex(ValueError, "(?i)" + field + ".*right"):
                    fig.canvas.draw()
                fig.set_size_inches(16, original[1])
                self.assert_inside(fig, artist, expected)

    def test_failed_export_is_atomic_and_same_figure_can_retry(self):
        for field, make, expected in CASES:
            for fmt in ("png", "svg"):
                with self.subTest(field=field, fmt=fmt), tempfile.TemporaryDirectory() as folder:
                    # No prior Agg draw. Each renderer must detect its own overflow.
                    fig, artist = make()
                    artist.set_gid("protected-text")
                    target = Path(folder) / f"{field}.{fmt}"
                    with self.assertRaisesRegex(ValueError, "(?i)" + field):
                        save_figure(fig, target, dpi=150)
                    self.assertEqual(list(target.parent.iterdir()), [])
                    target.write_bytes(b"keep this export")
                    with self.assertRaisesRegex(ValueError, "(?i)" + field):
                        save_figure(fig, target, dpi=150)
                    self.assertEqual(target.read_bytes(), b"keep this export")
                    self.assertEqual(list(target.parent.iterdir()), [target])
                    self.assertEqual(artist.get_text(), expected)

                    fig.set_size_inches(16, fig.get_figheight())
                    self.assertEqual(save_figure(fig, target, dpi=150), target)
                    self.assertEqual(list(target.parent.iterdir()), [target])
                    if fmt == "png":
                        with Image.open(target) as image:
                            self.assertEqual(image.width, 2400)
                            image.verify()
                    else:
                        self.assertIsNotNone(ET.parse(target).find(".//*[@id='protected-text']"))
                    self.assert_inside(fig, artist, expected)

    def test_author_can_repair_wording_or_offset_at_original_size(self):
        fig, title = wind()
        title.set_text("Great Falls peak gust reached 36.7 m/s on Sep 2")
        self.assert_inside(fig, title, "Great Falls peak gust reached 36.7 m/s on Sep 2")
        fig, label = battery()
        label.set_position((-42, -22))
        label.set_ha("right")
        self.assert_inside(fig, label, PRICE)

    def test_tight_expansion_and_explicit_crop_use_the_actual_output_frame(self):
        for fmt in ("png", "svg"):
            for field, make, _ in CASES:
                with self.subTest(field=field, fmt=fmt):
                    fig, _ = make()
                    # The intermediate measurement canvas is too small. The
                    # final automatic crop includes the protruding artist.
                    stream = io.BytesIO()
                    fig.savefig(stream, format=fmt, bbox_inches="tight", pad_inches=0)
                    self.assertTrue(stream.getvalue())
                    with self.assertRaisesRegex(ValueError, "(?i)" + field):
                        fig.savefig(io.BytesIO(), format=fmt)
            with self.subTest(crop=fmt):
                fig, ax = line([0, 1], [[1, 2]], spec=PlotSpec("Title", signature=""))
                fig.set_size_inches(10, 6)
                fig.savefig(io.BytesIO(), format=fmt)
                with self.assertRaisesRegex(ValueError, r"PlotSpec\.title"):
                    fig.savefig(io.BytesIO(), format=fmt, bbox_inches=Bbox.from_bounds(0, 0, 10, 4))
                fig.savefig(io.BytesIO(), format=fmt)

    def test_vertical_and_left_overflow_on_supplied_axes(self):
        for offset in [(-600, 0), (0, 600), (0, -600)]:
            with self.subTest(offset=offset):
                fig, ax = plt.subplots(figsize=(6, 5))
                line([0, 1, 2], [[0, 1, 2]], ax=ax,
                     focus=FocusAnnotation(1, 1, "Middle", offset=offset))
                limits = ax.get_xlim(), ax.get_ylim()
                with self.assertRaisesRegex(ValueError, r"FocusAnnotation\.label.*offset"):
                    fig.canvas.draw()
                self.assertEqual(limits, (ax.get_xlim(), ax.get_ylim()))
        fig, _ = line([0, 1], [[0, 1]], spec=PlotSpec("A short title"))
        fig.set_size_inches(8, 0.7)
        with self.assertRaisesRegex(ValueError, r"PlotSpec\.title"):
            fig.canvas.draw()

    def test_grouped_focus_uses_current_position_and_visibility(self):
        fig, ax = scatter([0, 1], [0, 1], focus=FocusAnnotation(
            observations=((0, 0),), label="Two observations at this coordinate",
            label_position=(0, 0)))
        label = next(t for t in ax.texts if isinstance(t, Annotation))
        for fmt in ("png", "svg"):
            with self.subTest(fmt=fmt):
                with self.assertRaisesRegex(ValueError, r"FocusAnnotation\.label.*label_position"):
                    fig.savefig(io.BytesIO(), format=fmt)
        label.set_visible(False)
        fig.canvas.draw()
        label.set_visible(True)
        label.xy = (.85, .65)
        label.set_position(label.xy)
        self.assert_inside(fig, label, "Two observations at this coordinate")

    def test_only_active_figurestead_text_is_checked(self):
        fig, label = battery()
        ax = label.axes
        ax.annotate("Caller text", (2024, 78), xytext=(1000, 0), textcoords="offset points")
        ax.set_xlim(1991, 2010)  # Matplotlib suppresses the off-view annotation.
        fig.canvas.draw()
        ax.set_xlim(1989.5, 2025.5)
        with self.assertRaisesRegex(ValueError, r"FocusAnnotation\.label"):
            fig.canvas.draw()
        label.remove()
        fig.canvas.draw()
        ax.clear()
        ax.set_title("Caller title " * 50, loc="left")
        fig.canvas.draw()


if __name__ == "__main__":
    unittest.main()
