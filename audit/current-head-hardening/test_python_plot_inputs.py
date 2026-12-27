#!/usr/bin/env python3
"""Headless regressions for the direct Python plotting input boundary."""

from __future__ import annotations

import math
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import warnings


os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/figurestead-python-input-validation-mpl")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from figurestead import (  # noqa: E402
    FocusAnnotation, PlotSpec, apply_scientific_pose, available_plots, heatmap, histogram, line, scatter, strip_summary,
)
from figurestead._ecdf import EcdfStep  # noqa: E402
from figurestead.plots import ecdf  # noqa: E402


class PythonPlotInputRegression(unittest.TestCase):
    def setUp(self) -> None:
        plt.close("all")

    def tearDown(self) -> None:
        plt.close("all")

    def test_shipped_title_profiles_request_regular_weight(self) -> None:
        from figurestead.profiles import PROFILES

        for key in ("deep_scope", "instrument", "monograph"):
            for profile in (key, PROFILES[key]):
                with self.subTest(profile=key, by_key=isinstance(profile, str)):
                    fig, ax = line([0, 1], [0, 1], profile=profile)
                    self.assertEqual(ax._left_title.get_fontweight(), "normal")
                    self.assertEqual(ax._left_title.get_fontfamily(), [PROFILES[key].title_family])
                    plt.close(fig)

    def test_custom_title_profiles_keep_medium_and_artist_overrides(self) -> None:
        from dataclasses import replace
        from figurestead.profiles import PROFILES

        for family in ("DejaVu Sans Mono", "STIXGeneral"):
            custom = replace(PROFILES["deep_scope"], title_family=family)
            for by_key in (False, True):
                with self.subTest(family=family, by_key=by_key), patch.dict(PROFILES, deep_scope=custom):
                    fig, ax = line([0, 1], [0, 1], profile="deep_scope" if by_key else custom)
                    self.assertEqual(ax._left_title.get_fontweight(), "medium")
                    self.assertEqual(ax._left_title.get_fontfamily(), [family])
                    ax._left_title.set_fontweight(700)
                    self.assertEqual(ax._left_title.get_fontweight(), 700)
                    plt.close(fig)

    def test_gallery_system_grammar_requests_regular_weight(self) -> None:
        from figurestead.gallery import build_gallery

        weights = []

        def inspect_save(fig, *args, **kwargs):
            weights.extend(text.get_fontweight() for ax in fig.axes for text in ax.texts
                           if text.get_text() == "SYSTEM GRAMMAR")

        with patch("matplotlib.figure.Figure.savefig", inspect_save):
            build_gallery(Path(os.environ["MPLCONFIGDIR"]) / "unused-gallery.png")
        self.assertEqual(weights, ["normal"])

    def assert_rejected_before_allocation(self, invoke, pattern: str) -> None:
        before = tuple(plt.get_fignums())
        with patch("figurestead.plots.ensure_axes") as ensure_axes:
            with self.assertRaisesRegex(ValueError, pattern):
                invoke()
            ensure_axes.assert_not_called()
        self.assertEqual(tuple(plt.get_fignums()), before)

    def test_direct_surface_remains_the_registered_six(self) -> None:
        self.assertEqual(
            tuple(available_plots()),
            ("strip_summary", "scatter", "line", "histogram", "heatmap", "ecdf"),
        )
        from figurestead import ecdf as public_ecdf
        from figurestead import render

        self.assertIs(public_ecdf, ecdf)
        direct, direct_ax = ecdf([1, 1, 3, 6])
        rendered, rendered_ax = render("ecdf", values=[1, 1, 3, 6])
        np.testing.assert_allclose(rendered_ax.lines[0].ecdf_jumps_x, [1, 3, 6])
        np.testing.assert_allclose(rendered_ax.lines[0].ecdf_jumps_f, [0.5, 0.75, 1])
        np.testing.assert_allclose(rendered_ax.lines[0].ecdf_vertices, direct_ax.lines[0].ecdf_vertices)
        plt.close(direct)
        plt.close(rendered)

    def test_histogram_flat_list_is_one_dataset(self) -> None:
        fig, ax = histogram([1, 2, 3])
        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(len(ax.patches), 1)
        plt.close(fig)

    def test_histogram_flat_array_is_one_dataset(self) -> None:
        fig, ax = histogram(np.array([1.0, 2.0, 3.0]), labels=["sample"])
        self.assertEqual(list(ax.lines[0].get_xdata()), [2.0, 2.0])
        plt.close(fig)

    def test_histogram_nested_values_are_multiple_datasets(self) -> None:
        fig, ax = histogram([[1, 2, 3], [4, 5]], labels=["first", "second"])
        self.assertEqual(len(ax.lines), 2)
        self.assertEqual(len(ax.patches), 2)
        self.assertEqual([item.get_text() for item in ax.get_legend().get_texts()], ["first · 2", "second · 4.5"])
        plt.close(fig)

    def test_histogram_two_dimensional_array_uses_rows_as_datasets(self) -> None:
        fig, ax = histogram(np.array([[1, 2], [3, 4]]), labels=["first", "second"])
        self.assertEqual(len(ax.lines), 2)
        plt.close(fig)

    def test_histogram_rejects_empty_input(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([]), r"histogram\.values: must contain at least one observation"
        )

    def test_histogram_rejects_empty_nested_dataset(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([[1, 2], []]), r"histogram\.values\[1\]: must contain at least one observation"
        )

    def test_histogram_rejects_mixed_scalar_and_nested_input(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([1, [2, 3]]), r"histogram\.values: .*cannot be mixed"
        )

    def test_histogram_rejects_three_dimensional_input(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram(np.zeros((2, 2, 2))), r"histogram\.values: must be a 1 or 2-dimensional"
        )

    def test_histogram_rejects_short_supplied_labels(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([[1, 2], [3, 4]], labels=["first"]),
            r"histogram\.labels: expected 2 entries, found 1",
        )

    def test_histogram_rejects_long_supplied_labels(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([[1, 2]], labels=["first", "second"]),
            r"histogram\.labels: expected 1 entries, found 2",
        )

    def test_histogram_rejects_invalid_bins(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([1, 2, 3], bins=0), r"histogram\.bins: invalid bin specification"
        )

    def test_histogram_rejects_nonboolean_shared_bins_before_allocation(self) -> None:
        for value in ("yes", 1, 0, None, np.True_, np.int64(1)):
            with self.subTest(value=value):
                self.assert_rejected_before_allocation(
                    lambda value=value: histogram([[0, 2], [10, 14]], bins=2, shared_bins=value),
                    r"histogram\.shared_bins: must be boolean",
                )

    def test_histogram_rejects_unknown_shared_rule_before_allocation(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([[0, 2], [10, 14]], bins="not-a-rule", shared_bins=True),
            r"histogram\.bins: invalid bin specification",
        )

    def test_histogram_rejects_invalid_stat_before_allocation(self) -> None:
        invalid = (
            "density", "ecdf", "probability", "Count", "fraction ", "counts",
            "", None, True, False, 1, 0, b"count", np.array("fraction"),
        )
        for value in invalid:
            with self.subTest(value=value):
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    self.assert_rejected_before_allocation(
                        lambda value=value: histogram(
                            [7, 9], bins=[0, 1, 3], stat=value, shared_bins=True),
                        r"histogram\.stat: must be 'count' or 'fraction'",
                    )
                self.assertEqual(caught, [])

    def test_line_accepts_one_dimensional_single_series(self) -> None:
        fig, ax = line([0, 1, 2], [0, 1, 0])
        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(len(ax.collections), 1)
        plt.close(fig)

    def test_line_preserves_normal_multi_series_output(self) -> None:
        fig, ax = line([0, 1], [[0, 1], [1, 0]], labels=["rising", "falling"])
        self.assertEqual(len(ax.lines), 2)
        self.assertEqual(len(ax.collections), 2)
        self.assertEqual([item.get_text() for item in ax.get_legend().get_texts()], ["rising", "falling"])
        plt.close(fig)

    def test_line_rejects_series_width_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: line([0, 1, 2], [[0, 1]]), r"line\.ys: each series must match line\.x length 3"
        )

    def test_line_rejects_short_supplied_labels(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: line([0, 1], [[0, 1], [1, 0]], labels=["first"]),
            r"line\.labels: expected 2 entries, found 1",
        )

    def test_line_rejects_long_supplied_labels(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: line([0, 1], [[0, 1]], labels=["first", "second"]),
            r"line\.labels: expected 1 entries, found 2",
        )

    def test_line_does_not_treat_supplied_empty_labels_as_omitted(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: line([0, 1], [[0, 1]], labels=[]), r"line\.labels: expected 1 entries, found 0"
        )

    def test_scatter_preserves_valid_categorized_points(self) -> None:
        fig, ax = scatter([0, 1], [1, 2], series=["a", "b"])
        self.assertGreaterEqual(len(ax.collections), 2)
        self.assertIsNotNone(ax.get_legend())
        plt.close(fig)

    def test_scatter_rejects_paired_vector_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: scatter([0, 1], [1]), r"scatter\.x: paired vectors must have equal lengths"
        )

    def test_scatter_rejects_series_cardinality_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: scatter([0, 1], [1, 2], series=["a"]),
            r"scatter\.x: paired vectors must have equal lengths",
        )

    def test_strip_preserves_valid_distribution(self) -> None:
        fig, ax = strip_summary(["a", "a", "b"], [1, 2, 3], series=["s", "s", "s"])
        self.assertEqual([item.get_text() for item in ax.get_xticklabels()], ["a", "b"])
        self.assertEqual(len(ax.lines), 4)
        plt.close(fig)

    def test_strip_rejects_duplicate_explicit_order(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: strip_summary(["a", "b"], [1, 2], order=["a", "a", "b"]),
            r"strip_summary\.order\[1\]: duplicate category 'a'",
        )

    def test_strip_rejects_observed_category_missing_from_order(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: strip_summary(["a", "b"], [1, 2], order=["a"]),
            r"strip_summary\.order: observed category 'b' is missing",
        )

    def test_strip_preserves_declared_unobserved_order_slot(self) -> None:
        fig, ax = strip_summary(["a"], [1], order=["a", "declared-empty"])
        self.assertEqual([item.get_text() for item in ax.get_xticklabels()], ["a", "declared-empty"])
        plt.close(fig)

    def test_strip_does_not_decide_fully_empty_declared_category_policy(self) -> None:
        fig, ax = strip_summary([], [], order=["declared-empty"])
        self.assertEqual([item.get_text() for item in ax.get_xticklabels()], ["declared-empty"])
        self.assertIn("n=0", [item.get_text() for item in ax.texts])
        plt.close(fig)

    def test_strip_rejects_paired_vector_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: strip_summary(["a", "b"], [1]),
            r"strip_summary\.groups: paired vectors must have equal lengths",
        )

    def test_strip_rejects_series_cardinality_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: strip_summary(["a", "b"], [1, 2], series=["s"]),
            r"strip_summary\.groups: paired vectors must have equal lengths",
        )

    def test_heatmap_preserves_valid_matrix_and_labels(self) -> None:
        fig, ax = heatmap([[1, 2], [3, 4]], xlabels=["x1", "x2"], ylabels=["y1", "y2"])
        self.assertEqual(len(ax.images), 1)
        self.assertEqual([item.get_text() for item in ax.get_xticklabels()], ["x1", "x2"])
        self.assertEqual([item.get_text() for item in ax.get_yticklabels()], ["y1", "y2"])
        plt.close(fig)

    def test_heatmap_rejects_xlabel_cardinality_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: heatmap([[1, 2]], xlabels=["x1"]),
            r"heatmap\.xlabels: expected 2 entries, found 1",
        )

    def test_heatmap_rejects_ylabel_cardinality_mismatch(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: heatmap([[1], [2]], ylabels=["y1"]),
            r"heatmap\.ylabels: expected 2 entries, found 1",
        )

    def test_heatmap_rejects_empty_matrix(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: heatmap(np.empty((0, 2))), r"heatmap\.matrix: must contain at least one observation"
        )

    def test_all_direct_numeric_surfaces_reject_each_nonfinite_value(self) -> None:
        for value in (math.nan, math.inf, -math.inf):
            cases = (
                (lambda value=value: strip_summary(["a", "b"], [1, value]), "strip_summary.values"),
                (lambda value=value: scatter([0, value], [1, 2]), "scatter.x"),
                (lambda value=value: line([0, 1], [[1, value]]), "line.ys"),
                (lambda value=value: histogram([1, value]), "histogram.values"),
                (lambda value=value: ecdf([1, value]), "ecdf.values"),
                (lambda value=value: heatmap([[1, value]]), "heatmap.matrix"),
            )
            for invoke, path in cases:
                if path == "line.ys" and math.isnan(value):
                    continue  # NaN y is admitted only by the ordinary line route.
                with self.subTest(value=value, path=path):
                    self.assert_rejected_before_allocation(invoke, rf"{path}: must contain only finite numbers")

    def test_line_rejects_masked_values_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: line(np.arange(3), values),
            r"line\.ys: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_scatter_rejects_masked_x_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: scatter(values, np.arange(3)),
            r"scatter\.x: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_scatter_rejects_masked_y_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: scatter(np.arange(3), values),
            r"scatter\.y: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_histogram_rejects_masked_data_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: histogram(values),
            r"histogram\.values: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_strip_rejects_masked_values_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: strip_summary(["a", "a", "b"], values),
            r"strip_summary\.values: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_heatmap_rejects_masked_matrix_before_allocation(self) -> None:
        values = np.ma.masked_equal(np.array([[12.4, -999.0], [13.1, 12.9]]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: heatmap(values),
            r"heatmap\.matrix: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_fully_unmasked_masked_array_is_rejected_consistently(self) -> None:
        values = np.ma.array([12.4, 13.1, 12.9], mask=False)
        self.assert_rejected_before_allocation(
            lambda: histogram(values),
            r"histogram\.values: masked arrays are not currently supported \(0 masked entries\)",
        )

    def test_nested_masked_array_cannot_be_stripped_by_outer_normalization(self) -> None:
        values = [np.ma.masked_equal(np.array([12.4, -999.0]), -999.0), np.array([13.1, 12.9])]
        self.assert_rejected_before_allocation(
            lambda: line(np.arange(2), values),
            r"line\.ys: masked arrays are not currently supported \(1 masked entry\)",
        )

    def test_ordinary_ndarray_and_later_render_succeed_after_mask_rejection(self) -> None:
        masked = np.ma.masked_equal(np.array([12.4, -999.0, 13.1]), -999.0)
        self.assert_rejected_before_allocation(
            lambda: line(np.arange(3), masked), r"line\.ys: masked arrays"
        )
        fig, ax = line(np.arange(3), np.array([12.4, 13.1, 12.9]))
        self.assertEqual(list(ax.lines[0].get_ydata()), [12.4, 13.1, 12.9])
        plt.close(fig)

    def test_numeric_category_nonfinite_is_rejected(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: strip_summary([1, math.nan], [1, 2]),
            r"strip_summary\.groups\[1\]: numeric category values must be finite",
        )

    def _category_calls(self, categories, ax=None):
        return (
            ("strip_summary.groups", lambda: strip_summary(categories, [3, 2, 100], ax=ax)),
            ("strip_summary.series", lambda: strip_summary(["A", "A", "B"], [3, 2, 100], series=categories, ax=ax)),
            ("scatter.series", lambda: scatter([0, 1, 2], [3, 2, 100], series=categories, ax=ax)),
        )

    def test_missing_category_guard_precedes_mixed_string_coercion(self) -> None:
        for missing in (math.nan, math.inf, -math.inf, np.float32("nan"), np.float64("inf")):
            for factory in (list, tuple):
                categories = factory(["Control", "nan", missing])
                for path, invoke in self._category_calls(categories):
                    with self.subTest(path=path, missing=missing, container=factory.__name__):
                        self.assert_rejected_before_allocation(
                            invoke, rf"{path}\[2\]: numeric category values must be finite"
                        )

    def test_missing_category_guard_covers_explicit_object_and_numeric_arrays(self) -> None:
        for missing in (math.nan, math.inf, -math.inf):
            for categories in (
                np.array(["Control", "nan", missing], dtype=object),
                np.array([1, 2, missing]),
            ):
                for path, invoke in self._category_calls(categories):
                    with self.subTest(path=path, missing=missing, dtype=categories.dtype):
                        self.assert_rejected_before_allocation(
                            invoke, rf"{path}\[2\]: numeric category values must be finite"
                        )

    def test_nonfinite_complex_categories_cannot_be_stringified(self) -> None:
        for missing in (complex(math.nan, 0), complex(0, math.inf), complex(-math.inf, 2)):
            for categories in (["Control", "nan", missing], np.array([1, 2, missing])):
                for path, invoke in self._category_calls(categories):
                    with self.subTest(path=path, missing=missing):
                        self.assert_rejected_before_allocation(
                            invoke, rf"{path}\[2\]: numeric category values must be finite"
                        )

    def test_literal_nan_inf_strings_remain_valid_categories(self) -> None:
        for factory in (list, np.array, lambda data: np.array(data, dtype=object)):
            categories = factory(["nan", "inf", "-inf"])
            for path, invoke in self._category_calls(categories):
                with self.subTest(path=path, factory=factory):
                    fig, ax = invoke()
                    if path == "strip_summary.groups":
                        self.assertEqual([t.get_text() for t in ax.get_xticklabels()], ["nan", "inf", "-inf"])
                        self.assertEqual([t.get_text() for t in ax.texts if getattr(t, "_figurestead_strip_count", False)], ["n=1"] * 3)
                    else:
                        self.assertEqual([t.get_text() for t in ax.get_legend().get_texts()], ["nan", "inf", "-inf"])
                    plt.close(fig)
        fig, ax = strip_summary(["Control", "nan", "nan"], [3, 2, 100])
        self.assertEqual([t.get_text() for t in ax.texts if getattr(t, "_figurestead_strip_count", False)], ["n=1", "n=2"])
        self.assertTrue(any(np.all(np.asarray(item.get_ydata()) == 51) for item in ax.lines))
        plt.close(fig)

    def test_category_guard_keeps_canonical_dtype_and_first_appearance(self) -> None:
        from figurestead.plots import _category_vector

        for categories in (["treatment", 0, 0], [2, 1, 2], [1 + 2j, 2 + 1j, 1 + 2j]):
            actual, unique = _category_vector(categories, path="category")
            expected = np.asarray(categories)
            np.testing.assert_array_equal(actual, expected)
            self.assertEqual(actual.dtype, expected.dtype)
            np.testing.assert_array_equal(unique, expected[:2])

    def test_category_guard_keeps_shape_mask_hash_and_comparison_boundaries(self) -> None:
        from figurestead.plots import _category_vector

        unhashable = np.empty(2, dtype=object)
        unhashable[:] = [{"a": 1}, {"b": 2}]
        for value, message in (
            ([[1, 2], [3, 4]], "one-dimensional"),
            (np.ma.array([1, 2], mask=False), "masked arrays"),
            (unhashable, "hashable"),
            (np.array([1, "Control"], dtype=object), "mutually comparable"),
            ([], "at least one category"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    _category_vector(value, path="category")
        empty, unique = _category_vector([], path="category", allow_empty=True)
        self.assertEqual(empty.size, 0)
        self.assertEqual(unique.size, 0)

    def test_missing_category_rejection_preserves_caller_axes(self) -> None:
        import hashlib
        import io
        import matplotlib as mpl

        def snapshot(fig, ax):
            fig.canvas.draw()
            return (
                tuple(ax.get_children()), tuple(fig.axes), tuple(ax.get_xlim()), tuple(ax.get_ylim()),
                tuple(ax.dataLim.bounds), tuple(ax.get_position().bounds), ax.get_autoscalex_on(),
                ax.get_autoscaley_on(), ax.get_title(), ax.get_xlabel(), ax.get_ylabel(),
                ax.get_facecolor(), ax.get_legend(), tuple(ax.get_xticks()), tuple(ax.get_yticks()),
                tuple(t.get_text() for t in ax.get_xticklabels()),
            )

        def exports(fig):
            results = []
            for format in ("png", "svg"):
                data = io.BytesIO()
                fig.savefig(data, format=format, metadata={"Date": None} if format == "svg" else {})
                results.append(hashlib.sha256(data.getvalue()).hexdigest())
            return tuple(results)

        with mpl.rc_context({"svg.hashsalt": "category-rejection"}):
            fig, ax = plt.subplots()
            ax.plot([0, 1], [2, 3], label="Existing")
            ax.scatter([0.5], [2.5])
            ax.legend()
            ax.set(title="Caller-owned", xlabel="Time", ylabel="Response", xlim=(-2, 4), ylim=(-1, 6))
            state, pixels = snapshot(fig, ax), exports(fig)
            for missing in (math.nan, math.inf, -math.inf):
                for categories in (["Control", "nan", missing], np.array(["Control", "nan", missing], dtype=object)):
                    for path, invoke in self._category_calls(categories, ax=ax):
                        with self.subTest(path=path, missing=missing):
                            with self.assertRaisesRegex(ValueError, rf"{path}\[2\]: numeric category values must be finite"):
                                invoke()
                            self.assertEqual(snapshot(fig, ax), state)
                            self.assertEqual(exports(fig), pixels)
            plt.close(fig)

    def test_upstream_stringification_is_not_reclassified_as_missing(self) -> None:
        # A pre-stringified ndarray has no remaining evidence of numeric NaN.
        categories = np.asarray(["Control", "nan", math.nan])
        for path, invoke in self._category_calls(categories):
            with self.subTest(path=path):
                fig, ax = invoke()
                self.assertIsNotNone(ax)
                plt.close(fig)

    def test_non_numeric_scientific_values_are_rejected_publicly(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: line(["0", "1"], [0, 1]), r"line\.x: must contain only real numbers"
        )

    def test_rejection_does_not_mutate_caller_axes(self) -> None:
        fig, ax = plt.subplots()
        before = (len(ax.lines), len(ax.collections), len(ax.patches), ax.get_title())
        with self.assertRaisesRegex(ValueError, r"line\.labels"):
            line([0, 1], [[0, 1], [1, 0]], labels=["only"], ax=ax)
        after = (len(ax.lines), len(ax.collections), len(ax.patches), ax.get_title())
        self.assertEqual(after, before)
        plt.close(fig)

    def test_point_series_slots_reject_before_axes(self) -> None:
        invalid = (
            ([0, 1], r"must be a mapping"),
            ("AB", r"must be a mapping"),
            (0, r"must be a mapping"),
            (np.ma.array([0]), r"masked arrays are not currently supported"),
            ({"A": True, "B": 0}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": np.bool_(False), "B": 1}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": -1, "B": 0}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": 1.2, "B": 0}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": None, "B": 0}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": "0", "B": 1}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": np.array([1]), "B": 0}, r"must be a nonnegative integer \(not boolean\)"),
            ({"A": 0}, r"observed series 'B' has no slot"),
            ({"A": 0, "B": 1, "quiet": -2}, r"series_slots\['quiet'\]"),
        )
        for family in ("scatter", "strip"):
            for slots, pattern in invalid:
                with self.subTest(family=family, slots=slots):
                    if family == "scatter":
                        invoke = lambda slots=slots: scatter(
                            [0, 1], [1, 2], series=["A", "B"], series_slots=slots)
                    else:
                        invoke = lambda slots=slots: strip_summary(
                            ["G", "G"], [1, 2], series=["A", "B"], series_slots=slots)
                    self.assert_rejected_before_allocation(invoke, pattern)
            with self.subTest(family=family, slots="anonymous"):
                if family == "scatter":
                    invoke = lambda: scatter([0, 1], [1, 2], series_slots={0: 1})
                else:
                    invoke = lambda: strip_summary(["G", "H"], [1, 2], series_slots={"G": 0})
                self.assert_rejected_before_allocation(
                    invoke, r"keyed slots require an explicit series")
        self.assert_rejected_before_allocation(
            lambda: scatter([0, 1], [1, 2], series=["A"], series_slots={"A": -1}),
            r"scatter\.x: paired vectors must have equal lengths",
        )
        self.assert_rejected_before_allocation(
            lambda: scatter([0, math.nan], [1, 2], series=["A", "B"], series_slots={"A": 0, "B": 1}),
            r"scatter\.x: must contain only finite numbers",
        )

    def test_point_series_slots_accept_inactive_keys_and_explicit_numeric_zero(self) -> None:
        fig, ax = scatter([0, 1, 2, 3], [1, 2, 3, 4], series=[0, 0, 1, 1],
                          series_slots={0: np.int64(3), 1: np.uint64(0), "inactive": 4})
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["0", "1"])
        plt.close(fig)
        fig, ax = strip_summary(["G", "G"], [1, 2], series=[0, 0], series_slots={0: 2, "quiet": 0})
        self.assertIsNone(ax.get_legend())
        plt.close(fig)
        fig, ax = strip_summary([], [], series=[], series_slots={"quiet": 0}, order=["empty"])
        self.assertEqual([text.get_text() for text in ax.get_xticklabels()], ["empty"])
        self.assertIn("n=0", [text.get_text() for text in ax.texts])
        plt.close(fig)

    def test_point_styles_reject_before_axes(self) -> None:
        bad_point = (
            ([14], r"must be a mapping"),
            ("size", r"must be a mapping"),
            (0, r"must be a mapping"),
            (np.ma.array([14]), r"masked arrays are not currently supported"),
            ({"size": True}, r"finite positive marker area"),
            ({"size": np.bool_(False)}, r"finite positive marker area"),
            ({"size": 0}, r"finite positive marker area"),
            ({"size": -4}, r"finite positive marker area"),
            ({"size": math.nan}, r"finite positive marker area"),
            ({"size": math.inf}, r"finite positive marker area"),
            ({"size": "14"}, r"finite positive marker area"),
            ({"size": None}, r"finite positive marker area"),
            ({"size": np.array(14.0)}, r"finite positive marker area"),
            ({"alpha": True}, r"finite opacity"),
            ({"alpha": False}, r"finite opacity"),
            ({"alpha": np.bool_(True)}, r"finite opacity"),
            ({"alpha": -0.01}, r"finite opacity"),
            ({"alpha": 1.01}, r"finite opacity"),
            ({"alpha": math.nan}, r"finite opacity"),
            ({"alpha": math.inf}, r"finite opacity"),
            ({"alpha": "0.5"}, r"finite opacity"),
            ({"alpha": None}, r"finite opacity"),
            ({"marker": "o"}, r"circle, square, triangle, or diamond"),
            ({"marker": "Circle"}, r"circle, square, triangle, or diamond"),
            ({"marker": None}, r"circle, square, triangle, or diamond"),
            ({"marker": 1}, r"circle, square, triangle, or diamond"),
            ({"linewidth": 1}, r"unknown field"),
            ({"color": "#000000"}, r"unknown field"),
            ({"s": 12}, r"unknown field"),
        )
        bad_series = (
            ([{"size": 14}], r"must be a mapping from series keys"),
            ("Recent", r"must be a mapping from series keys"),
            (4, r"must be a mapping from series keys"),
            (np.ma.array([14]), r"masked arrays are not currently supported"),
            ({"A": 14}, r"must be a mapping of marker fields"),
            ({"A": "circle"}, r"must be a mapping of marker fields"),
            ({"quiet": {"size": -1}}, r"series_styles\['quiet'\]\['size'\]"),
            ({"quiet": {"marker": "star"}}, r"series_styles\['quiet'\]\['marker'\]"),
            ({"quiet": {"zorder": 5}}, r"unknown field"),
            ({"A": {"alpha": np.ma.array(0.2, mask=True)}}, r"masked arrays are not currently supported"),
            ({}, r"keyed styles require an explicit series"),
        )
        for family in ("scatter", "strip"):
            for style, pattern in bad_point:
                with self.subTest(family=family, style=style):
                    if family == "scatter":
                        invoke = lambda style=style: scatter(
                            [0, 1], [1, 2], series=["A", "B"], point_style=style)
                    else:
                        invoke = lambda style=style: strip_summary(
                            ["G", "G"], [1, 2], series=["A", "B"], point_style=style)
                    self.assert_rejected_before_allocation(invoke, pattern)
            for style, pattern in bad_series:
                with self.subTest(family=family, series_styles=style):
                    if family == "scatter":
                        if style == {}:
                            invoke = lambda: scatter([0, 1], [1, 2], series_styles={})
                        else:
                            invoke = lambda style=style: scatter(
                                [0, 1], [1, 2], series=["A", "B"], series_styles=style)
                    else:
                        if style == {}:
                            invoke = lambda: strip_summary(["G", "H"], [1, 2], series_styles={})
                        else:
                            invoke = lambda style=style: strip_summary(
                                ["G", "G"], [1, 2], series=["A", "B"], series_styles=style)
                    self.assert_rejected_before_allocation(invoke, pattern)
            with self.subTest(family=family, series_styles="anonymous-invalid"):
                if family == "scatter":
                    invoke = lambda: scatter([0, 1], [1, 2], series_styles={"A": {"size": -5}})
                else:
                    invoke = lambda: strip_summary(
                        ["G", "H"], [1, 2], series_styles={"G": {"marker": "star"}})
                self.assert_rejected_before_allocation(
                    invoke, r"keyed styles require an explicit series")

    def test_point_styles_accept_inactive_empty_and_explicit_numeric_zero(self) -> None:
        fig, ax = scatter(
            [0, 1, 2, 3], [1, 2, 3, 4], series=[0, 0, 1, 1],
            point_style={"size": np.float64(12), "alpha": np.float64(0.4)},
            series_styles={0: {"marker": "diamond", "size": np.int64(20)}, "quiet": {"alpha": 0}},
        )
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["0", "1"])
        plt.close(fig)
        fig, ax = scatter(
            [0, 1], [1, 2], series=[0, "A"],
            series_styles={0: {"size": 10}, "0": {"size": 15}, "A": {"marker": "square"}},
        )
        labelled = [artist for artist in ax.collections if getattr(artist, "_figurestead_authored_label", False)]
        self.assertEqual([artist.get_label() for artist in labelled], ["0", "A"])
        self.assertEqual(float(labelled[0].get_sizes()[0]), 15.0)
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["0", "A"])
        plt.close(fig)
        fig, ax = scatter([0, 1], [1, 2], series=["A", "B"], point_style={}, series_styles={})
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["A", "B"])
        plt.close(fig)
        fig, ax = scatter([0, 1], [1, 2], point_style={"marker": "triangle", "alpha": 0, "size": 9})
        self.assertIsNone(ax.get_legend())
        plt.close(fig)
        fig, ax = strip_summary(
            [], [], series=[], series_styles={"quiet": {"alpha": 0, "marker": "circle"}}, order=["empty"])
        self.assertEqual([text.get_text() for text in ax.get_xticklabels()], ["empty"])
        self.assertIn("n=0", [text.get_text() for text in ax.texts])
        plt.close(fig)

    def test_series_orders_reject_before_axes(self) -> None:
        invalid = (
            (["A", "B", "A"], None, r"draw_order\[2\]: duplicate series 'A'"),
            (["A", "A"], None, r"draw_order\[1\]: duplicate series 'A'"),
            (None, ["B", "A", "B"], r"legend_order\[2\]: duplicate series 'B'"),
            (["A", "B", "Nope"], None, r"draw_order\[2\]: unknown series 'Nope'"),
            (None, ["A", "B", "Missing"], r"legend_order\[2\]: unknown series 'Missing'"),
            (["A"], None, r"draw_order: observed series 'B' is missing"),
            (None, ["B"], r"legend_order: observed series 'A' is missing"),
            (["A", "B", "quiet"], None, r"draw_order\[2\]: unknown series 'quiet'"),
            ("AB", None, r"draw_order: must be a non-string sequence of series keys"),
            (None, "BA", r"legend_order: must be a non-string sequence of series keys"),
            (5, None, r"draw_order: must be a list, tuple, or one-dimensional array"),
            (None, object(), r"legend_order: must be a list, tuple, or one-dimensional array"),
            (np.ma.array(["A", "B"]), None, r"draw_order: masked arrays are not currently supported"),
            (["A", "B", math.nan], None, r"draw_order\[2\]: numeric series keys must be finite"),
            ([{"A": 1}, "B"], None, r"draw_order\[0\]: series keys must be hashable"),
        )
        for family in ("scatter", "strip"):
            for draw_order, legend_order, pattern in invalid:
                with self.subTest(family=family, draw_order=draw_order, legend_order=legend_order):
                    styles = {"quiet": {"size": 8}}
                    if family == "scatter":
                        invoke = lambda draw_order=draw_order, legend_order=legend_order, styles=styles: scatter(
                            [0, 1], [1, 2], series=["A", "B"], series_styles=styles,
                            draw_order=draw_order, legend_order=legend_order)
                    else:
                        invoke = lambda draw_order=draw_order, legend_order=legend_order, styles=styles: strip_summary(
                            ["G", "G"], [1, 2], series=["A", "B"], series_styles=styles,
                            draw_order=draw_order, legend_order=legend_order)
                    self.assert_rejected_before_allocation(invoke, pattern)
            for argument in ("draw_order", "legend_order"):
                with self.subTest(family=family, anonymous=argument):
                    if family == "scatter":
                        invoke = lambda argument=argument: scatter([0, 1], [1, 2], **{argument: 5})
                    else:
                        invoke = lambda argument=argument: strip_summary(
                            ["G", "H"], [1, 2], **{argument: ["G"]})
                    noun = "draw order" if argument == "draw_order" else "legend order"
                    self.assert_rejected_before_allocation(
                        invoke, rf"{noun} requires an explicit series")
        held, held_ax = plt.subplots()
        held_ax.set_title("unchanged")
        caller = held_ax.scatter([0], [1], c="black", label="Caller")
        before = (held_ax.get_title(), len(held_ax.collections), len(held_ax.lines),
                  caller.get_zorder(), held_ax.get_legend())
        with self.assertRaisesRegex(ValueError, r"scatter\.draw_order\[1\]: duplicate series 'A'"):
            scatter([0, 1], [2, 3], series=["A", "B"], draw_order=["A", "A"], ax=held_ax)
        self.assertEqual(
            (held_ax.get_title(), len(held_ax.collections), len(held_ax.lines),
             caller.get_zorder(), held_ax.get_legend()),
            before)
        with self.assertRaisesRegex(ValueError, r"scatter\.legend_order: legend order requires an explicit series"):
            scatter([0, 1], [2, 3], legend_order=["A"], ax=held_ax)
        self.assertEqual(
            (held_ax.get_title(), len(held_ax.collections), len(held_ax.lines),
             caller.get_zorder(), held_ax.get_legend()),
            before)
        plt.close(held)
        bare, bare_ax = plt.subplots()
        bare_ax.set_title("unchanged")
        with self.assertRaisesRegex(ValueError, r"strip_summary\.draw_order: draw order requires an explicit series"):
            strip_summary(["G", "H"], [1, 2], draw_order=["G"], ax=bare_ax)
        self.assertEqual((bare_ax.get_title(), len(bare_ax.collections), len(bare_ax.lines)),
                         ("unchanged", 0, 0))
        plt.close(bare)
        for invoke in (
            lambda: line([0, 1], [0, 1], draw_order=["A"]),
            lambda: histogram([0, 1], legend_order=["A"]),
            lambda: heatmap([[1, 2], [3, 4]], draw_order=["A"]),
        ):
            with self.subTest(invoke=invoke):
                before_figs = tuple(plt.get_fignums())
                with patch("figurestead.plots.ensure_axes") as ensure_axes:
                    with self.assertRaises(TypeError):
                        invoke()
                    ensure_axes.assert_not_called()
                self.assertEqual(tuple(plt.get_fignums()), before_figs)

    def test_series_orders_accept_inactive_slot_keys_without_phantoms(self) -> None:
        slots = {"A": 0, "B": 1, "quiet": 4, 0: 2}
        fig, ax = scatter(
            [0, 1, 2, 3], [1, 2, 3, 4], series=["A", "B", "A", "B"], series_slots=slots,
            draw_order=["quiet", "B", "A"], legend_order=["B", "quiet", "A"])
        self.assertEqual([artist.get_label() for artist in ax.collections
                          if getattr(artist, "_figurestead_authored_label", False)], ["B", "A"])
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["B", "A"])
        plt.close(fig)
        fig, ax = strip_summary(
            ["G", "G"], [1, 2], series=[0, "A"], series_slots={0: 3, "0": 1, "A": 0, "quiet": 2},
            draw_order=[0, "0", "A"], legend_order=["A", "quiet", "0"])
        labelled = [artist.get_label() for artist in ax.collections
                    if getattr(artist, "_figurestead_authored_label", False)]
        self.assertEqual(labelled, ["0", "A"])
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["A", "0"])
        self.assertNotIn("quiet", labelled)
        plt.close(fig)
        fig, ax = strip_summary([], [], series=[], series_slots={"quiet": 0},
                                draw_order=["quiet"], legend_order=["quiet"], order=["empty"])
        self.assertEqual([text.get_text() for text in ax.get_xticklabels()], ["empty"])
        self.assertIsNone(ax.get_legend())
        self.assertEqual(len(ax.collections), 0)
        plt.close(fig)

    def test_series_orders_reject_sets_frozensets_and_mappings(self) -> None:
        unordered = (
            ({"Historical", "Recent"}, "set"),
            (frozenset({"Historical", "Recent"}), "frozenset"),
            ({"Historical": 0, "Recent": 1}, "mapping"),
        )
        for family in ("scatter", "strip"):
            for order, kind in unordered:
                for argument in ("draw_order", "legend_order"):
                    with self.subTest(family=family, kind=kind, argument=argument):
                        if family == "scatter":
                            invoke = lambda order=order, argument=argument: scatter(
                                [0, 0], [0, 0], series=["Historical", "Recent"],
                                profile="monograph", **{argument: order})
                        else:
                            invoke = lambda order=order, argument=argument: strip_summary(
                                ["East", "West"], [0, 0], series=["Historical", "Recent"],
                                profile="monograph", **{argument: order})
                        self.assert_rejected_before_allocation(
                            invoke, rf"{argument}: must be an ordered sequence of series keys")
        order = {"Historical", "Recent"}
        self.assert_rejected_before_allocation(
            lambda: scatter(
                [0, 0], [0, 0], series=["Historical", "Recent"], profile="monograph",
                draw_order=order, legend_order=order),
            r"scatter\.draw_order: must be an ordered sequence of series keys")
        self.assert_rejected_before_allocation(
            lambda: strip_summary(
                ["East", "West"], [0, 0], series=["Historical", "Recent"], profile="monograph",
                draw_order=order, legend_order=order),
            r"strip_summary\.draw_order: must be an ordered sequence of series keys")
        held, held_ax = plt.subplots()
        held_ax.set_title("unchanged")
        caller = held_ax.scatter([0], [1], c="black", label="Caller")
        before = (held_ax.get_title(), len(held_ax.collections), len(held_ax.lines),
                  caller.get_zorder(), held_ax.get_legend())
        with self.assertRaisesRegex(ValueError, r"scatter\.draw_order: must be an ordered sequence"):
            scatter([0, 0], [0, 0], series=["Historical", "Recent"], profile="monograph",
                    draw_order=order, legend_order=order, ax=held_ax)
        self.assertEqual(
            (held_ax.get_title(), len(held_ax.collections), len(held_ax.lines),
             caller.get_zorder(), held_ax.get_legend()),
            before)
        plt.close(held)
        for family in ("scatter", "strip"):
            for container in (
                ["Historical", "Recent"],
                ("Historical", "Recent"),
                np.array(["Historical", "Recent"]),
            ):
                with self.subTest(family=family, container=type(container).__name__):
                    kwargs = dict(
                        series=["Historical", "Recent"], profile="monograph",
                        draw_order=container, legend_order=list(reversed(container)))
                    if family == "scatter":
                        fig, ax = scatter([0, 0], [0, 0], **kwargs)
                    else:
                        fig, ax = strip_summary(["East", "West"], [0, 0], **kwargs)
                    labelled = {artist.get_label(): artist for artist in ax.collections
                                if getattr(artist, "_figurestead_authored_label", False)}
                    self.assertEqual(set(labelled), {"Historical", "Recent"})
                    self.assertLess(labelled["Historical"].get_zorder(), labelled["Recent"].get_zorder())
                    self.assertEqual(
                        [text.get_text() for text in ax.get_legend().get_texts()],
                        ["Recent", "Historical"])
                    plt.close(fig)
        from collections.abc import Set as AbstractSet

        class _HashOrderedKeys(AbstractSet):
            def __init__(self, values):
                self._values = set(values)
                self.iterated = False

            def __iter__(self):
                self.iterated = True
                return iter(self._values)

            def __contains__(self, value):
                return value in self._values

            def __len__(self):
                return len(self._values)

        unordered_views = (
            ("iterator", lambda: iter({"Historical", "Recent"})),
            ("set-like", lambda: _HashOrderedKeys({"Historical", "Recent"})),
        )
        for family in ("scatter", "strip"):
            for kind, build in unordered_views:
                for argument in ("draw_order", "legend_order"):
                    with self.subTest(family=family, kind=kind, argument=argument):
                        order = build()
                        if family == "scatter":
                            invoke = lambda order=order, argument=argument: scatter(
                                [0, 0], [0, 0], series=["Historical", "Recent"],
                                profile="monograph", **{argument: order})
                        else:
                            invoke = lambda order=order, argument=argument: strip_summary(
                                ["East", "West"], [0, 0], series=["Historical", "Recent"],
                                profile="monograph", **{argument: order})
                        self.assert_rejected_before_allocation(
                            invoke, rf"{argument}: must be a list, tuple, or one-dimensional array")
                        if kind == "iterator":
                            self.assertEqual(set(order), {"Historical", "Recent"})
                        else:
                            self.assertFalse(order.iterated)

    def test_ecdf_geometry_jumps_ties_and_plateaus(self) -> None:
        from unittest.mock import patch

        with patch("matplotlib.axes.Axes.ecdf", create=True) as axes_ecdf:
            fig, ax = ecdf([6, 1, 1, 3])
            axes_ecdf.assert_not_called()
        step = ax.lines[0]
        self.assertIsInstance(step, EcdfStep)
        self.assertEqual(step.get_marker(), "None")
        self.assertEqual(step.ecdf_sample_size, 4)
        np.testing.assert_allclose(step.ecdf_jumps_x, [1, 3, 6])
        np.testing.assert_allclose(step.ecdf_jumps_f, [0.5, 0.75, 1])
        np.testing.assert_allclose(step.ecdf_vertices, [[1, 0], [1, 0.5], [3, 0.5], [3, 0.75], [6, 0.75], [6, 1]])
        self.assertEqual(set(np.unique(step.ecdf_vertices[:, 0])), {1, 3, 6})
        self.assertIsNone(ax.get_legend())
        self.assertEqual(len(ax.collections), 0)
        self.assertTrue(all(isinstance(line, EcdfStep) for line in ax.lines))
        self.assertFalse(any("median" in text.get_text().lower() or "quantile" in text.get_text().lower()
                             for text in ax.texts))
        plt.close(fig)

        fig, ax = ecdf([[4], [4, 4, 4]])
        self.assertEqual([line.ecdf_sample_size for line in ax.lines], [1, 3])
        np.testing.assert_allclose(ax.lines[0].ecdf_vertices, [[4, 0], [4, 1]])
        np.testing.assert_allclose(ax.lines[1].ecdf_vertices, ax.lines[0].ecdf_vertices)
        np.testing.assert_allclose(ax.lines[1].ecdf_jumps_f, [1])
        self.assertEqual(set(np.unique(ax.lines[0].ecdf_vertices[:, 0])), {4})
        plt.close(fig)

        fig, ax = ecdf([[1, 1, 3, 6], [4]])
        np.testing.assert_allclose(ax.lines[0].ecdf_jumps_f, [0.5, 0.75, 1])
        np.testing.assert_allclose(ax.lines[1].ecdf_vertices, [[1, 0], [4, 0], [4, 1], [6, 1]])
        self.assertEqual(ax.lines[1].ecdf_sample_size, 1)
        self.assertEqual(list(ax.lines[1].ecdf_jumps_x), [4])
        plt.close(fig)

        fig, ax = ecdf([[0, 0, 1], [1, 2]])
        self.assertEqual([line.ecdf_sample_size for line in ax.lines], [3, 2])
        np.testing.assert_allclose(ax.lines[0].ecdf_jumps_f, [2 / 3, 1])
        np.testing.assert_allclose(ax.lines[1].ecdf_jumps_f, [0.5, 1])
        np.testing.assert_allclose(ax.lines[0].ecdf_vertices[-1], [2, 1])
        np.testing.assert_allclose(ax.lines[1].ecdf_vertices[0], [0, 0])
        np.testing.assert_allclose(ax.lines[1].ecdf_vertices[1], [1, 0])
        plt.close(fig)

        fig, ax = ecdf([5, 5, 5])
        self.assertEqual(ax.lines[0].ecdf_sample_size, 3)
        self.assertEqual(set(np.unique(ax.lines[0].ecdf_vertices[:, 0])), {5})
        np.testing.assert_allclose(ax.lines[0].ecdf_vertices, [[5, 0], [5, 1]])
        plt.close(fig)

        fig, ax = plt.subplots()
        ax.scatter([-2, 8], [-1, 0.2])
        ecdf([1, 1, 3, 6], ax=ax)
        fig.canvas.draw()
        self.assertLess(ax.get_xlim()[0], -2)
        self.assertGreater(ax.get_xlim()[1], 8)
        self.assertLess(ax.get_ylim()[0], -1)
        self.assertGreater(ax.get_ylim()[1], 1)
        plt.close(fig)

        fig, ax = plt.subplots()
        ax.set_xlim(10, 12)
        ax.set_ylim(10, 12)
        ecdf([1, 2, 3], ax=ax)
        self.assertEqual(ax.get_xlim(), (10, 12))
        self.assertEqual(ax.get_ylim(), (10, 12))
        plt.close(fig)

    def test_ecdf_rejects_inexact_binary64_before_axes(self) -> None:
        q = 2**53
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
            len(owned.collections), len(owned.patches), owned.get_title(),
        )
        rejected = (
            lambda: ecdf(np.array([q, q + 1], dtype=np.int64), ax=owned),
            lambda: ecdf([[q], [q + 1]], ax=owned),
            lambda: ecdf([q + 1], ax=owned),
            lambda: ecdf(np.array([q + 1], dtype=np.int64), ax=owned),
            lambda: ecdf([np.int64(q + 1), 1.0], ax=owned),
        )
        for invoke in rejected:
            with self.subTest(invoke=invoke):
                self.assert_rejected_before_allocation(
                    invoke, r"ecdf\.values.*must convert exactly to a finite binary64 plotting coordinate")
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
                len(owned.collections), len(owned.patches), owned.get_title(),
            ),
            before,
        )
        plt.close(fig)

        admitted, admitted_ax = ecdf(np.array([q, q + 2], dtype=np.int64))
        np.testing.assert_allclose(admitted_ax.lines[0].ecdf_jumps_x, [q, q + 2])
        np.testing.assert_allclose(admitted_ax.lines[0].ecdf_jumps_f, [0.5, 1.0])
        self.assertEqual(admitted_ax.lines[0].ecdf_sample_size, 2)
        self.assertEqual(len(np.unique(admitted_ax.lines[0].ecdf_jumps_x)), 2)
        plt.close(admitted)

        separate, separate_ax = ecdf([[q], [q + 2]])
        np.testing.assert_allclose(separate_ax.lines[0].ecdf_jumps_x, [q])
        np.testing.assert_allclose(separate_ax.lines[1].ecdf_jumps_x, [q + 2])
        self.assertEqual(float(separate_ax.lines[0].ecdf_vertices[-1, 0]), float(q + 2))
        self.assertEqual(float(separate_ax.lines[0].ecdf_vertices[-1, 1]), 1.0)
        self.assertEqual(float(separate_ax.lines[1].ecdf_vertices[0, 0]), float(q))
        self.assertEqual(float(separate_ax.lines[1].ecdf_vertices[0, 1]), 0.0)
        plt.close(separate)

        wide, wide_ax = ecdf(np.array([2**63], dtype=np.uint64))
        self.assertEqual(float(wide_ax.lines[0].ecdf_jumps_x[0]), float(2**63))
        self.assertEqual(float(wide_ax.lines[0].ecdf_jumps_f[0]), 1.0)
        self.assertEqual(wide_ax.lines[0].ecdf_sample_size, 1)
        plt.close(wide)

    def test_ecdf_nested_python_rows_reject_inexact_integers(self) -> None:
        q = 2**53
        row = [float(q), q + 1]
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
            len(owned.collections), len(owned.patches), owned.get_title(),
        )
        rejected = (
            lambda: ecdf(row, ax=owned),
            lambda: ecdf([row], ax=owned),
            lambda: ecdf([row, [0]], ax=owned),
        )
        for invoke in rejected:
            with self.subTest(invoke=invoke):
                self.assert_rejected_before_allocation(
                    invoke, r"ecdf\.values.*must convert exactly to a finite binary64 plotting coordinate")
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
                len(owned.collections), len(owned.patches), owned.get_title(),
            ),
            before,
        )
        plt.close(fig)

        exact = [float(q), q + 2]
        for values in (exact, [exact], [exact, [0]]):
            with self.subTest(values=values):
                drawn, drawn_ax = ecdf(values)
                np.testing.assert_allclose(drawn_ax.lines[0].ecdf_jumps_x, [q, q + 2])
                np.testing.assert_allclose(drawn_ax.lines[0].ecdf_jumps_f, [0.5, 1.0])
                self.assertEqual(len(np.unique(drawn_ax.lines[0].ecdf_jumps_x)), 2)
                plt.close(drawn)

    def test_ecdf_array_like_rows_check_each_scalar(self) -> None:
        rows = [np.array([1, 1, 3]), np.array([2, 4])]
        fig, ax = ecdf(rows)
        self.assertEqual([step.ecdf_sample_size for step in ax.lines], [3, 2])
        np.testing.assert_allclose(ax.lines[0].ecdf_jumps_x, [1, 3])
        np.testing.assert_allclose(ax.lines[0].ecdf_jumps_f, [2 / 3, 1])
        np.testing.assert_allclose(ax.lines[1].ecdf_jumps_x, [2, 4])
        np.testing.assert_allclose(ax.lines[1].ecdf_jumps_f, [0.5, 1])
        self.assertEqual(float(ax.lines[0].ecdf_vertices[-1, 1]), 1.0)
        self.assertEqual(float(ax.lines[1].ecdf_vertices[-1, 1]), 1.0)
        plt.close(fig)

        q = 2**53
        self.assert_rejected_before_allocation(
            lambda: ecdf([np.array([q], dtype=np.int64), np.array([q + 1], dtype=np.int64)]),
            r"ecdf\.values.*must convert exactly to a finite binary64 plotting coordinate",
        )

    def test_ecdf_rejects_set_iterators_before_axes(self) -> None:
        names = {"short", "long"}
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
            len(owned.collections), len(owned.patches), owned.get_title(),
        )
        pending = {}
        rejected = (
            ("labels", iter(names), r"ecdf\.labels: must be a list, tuple, or one-dimensional array"),
            ("series_keys", iter(names), r"ecdf\.series_keys: must be a list, tuple, or one-dimensional array"),
            ("series_slots", iter({0, 1}), r"ecdf\.series_slots: must be a list, tuple, or one-dimensional array"),
        )
        for argument, iterator, pattern in rejected:
            pending[argument] = iterator
            kwargs = {argument: iterator, "ax": owned}
            if argument == "series_keys":
                kwargs["labels"] = ["short", "long"]
                kwargs["line_styles"] = {"short": "dash"}
            with self.subTest(argument=argument):
                self.assert_rejected_before_allocation(
                    lambda kwargs=kwargs: ecdf([[1], [10]], **kwargs), pattern)
        self.assertEqual(set(pending["labels"]), names)
        self.assertEqual(set(pending["series_keys"]), names)
        self.assertEqual(set(pending["series_slots"]), {0, 1})
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
                len(owned.collections), len(owned.patches), owned.get_title(),
            ),
            before,
        )
        plt.close(fig)

        fig, ax = ecdf(
            [[1], [10]], labels=["short", "long"], series_keys=["short", "long"],
            line_styles={"short": "dash"},
        )
        self.assertEqual(ax.lines[0].get_label(), "short")
        self.assertEqual(ax.lines[0].get_linestyle(), "--")
        self.assertEqual(float(ax.lines[0].ecdf_jumps_x[0]), 1.0)
        self.assertEqual(ax.lines[1].get_label(), "long")
        self.assertEqual(ax.lines[1].get_linestyle(), "-")
        plt.close(fig)

    def test_ecdf_rejects_invalid_data_and_metadata_before_axes(self) -> None:
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
            len(owned.collections), len(owned.patches), owned.get_title(),
        )
        cases = (
            (lambda: ecdf([]), r"ecdf\.values: must contain at least one observation"),
            (lambda: ecdf([[1, 2], []]), r"ecdf\.values\[1\]: must contain at least one observation"),
            (lambda: ecdf([1, [2, 3]]), r"ecdf\.values: .*cannot be mixed"),
            (lambda: ecdf(np.zeros((2, 2, 2))), r"ecdf\.values: must be a 1 or 2-dimensional"),
            (lambda: ecdf([1, "a"]), r"ecdf\.values: must contain only real numbers"),
            (lambda: ecdf(np.ma.array([1.0, 2.0], mask=[False, True])),
             r"ecdf\.values: masked arrays are not currently supported \(1 masked entry\)"),
            (lambda: ecdf([[1, 2], [3, 4]], labels=["only"]), r"ecdf\.labels: expected 2 entries, found 1"),
            (lambda: ecdf([1, 2], labels="sample"), r"ecdf\.labels: must be a non-string sequence"),
            (lambda: ecdf([[1], [2]], series_slots=[True, 0]), r"ecdf\.series_slots\[0\]: must be a nonnegative integer"),
            (lambda: ecdf([[1], [2]], series_slots=[-1, 0]), r"ecdf\.series_slots\[0\]: must be a nonnegative integer"),
            (lambda: ecdf([[1], [2]], series_slots=[0]), r"ecdf\.series_slots: expected 2 entries, found 1"),
            (lambda: ecdf([[1], [2]], series_keys=["a", " "]), r"ecdf\.series_keys: must contain unique nonblank strings"),
            (lambda: ecdf([[1], [2]], series_keys=["a", "a"]), r"ecdf\.series_keys: must be unique"),
            (lambda: ecdf([[1], [2]], line_styles={"a": "dash"}), r"ecdf\.line_styles: requires series_keys"),
            (lambda: ecdf([[1], [2]], series_keys=["a", "b"], line_styles=["dash"]),
             r"ecdf\.line_styles: must be a mapping"),
            (lambda: ecdf([[1], [2]], series_keys=["a", "b"], line_styles={"b": "dotted"}),
             r"ecdf\.line_styles: styles must be solid, dash, dot or dash-dot"),
        )
        for invoke, pattern in cases:
            with self.subTest(pattern=pattern):
                self.assert_rejected_before_allocation(invoke, pattern)
        with self.assertRaisesRegex(ValueError, r"ecdf\.values: must contain only finite numbers"):
            ecdf([1, math.nan], series_slots=[0], line_styles={"a": "dash"}, ax=owned)
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
                len(owned.collections), len(owned.patches), owned.get_title(),
            ),
            before,
        )
        plt.close(fig)

    def test_ecdf_labels_theme_and_series_identity(self) -> None:
        from dataclasses import replace
        from figurestead import PlotSpec, get_theme

        fig, ax = ecdf([1, 2, 3])
        self.assertEqual(ax.get_ylabel(), "Cumulative fraction of observations")
        self.assertEqual(ax._left_title.get_text(), "Empirical CDF")
        plt.close(fig)

        authored = PlotSpec("Kept title", ylabel="Path length rank", xlabel="Miles")
        fig, ax = ecdf([1, 2], spec=authored, labels=["only"])
        self.assertEqual(authored.ylabel, "Path length rank")
        self.assertEqual(ax.get_ylabel(), "Path length rank")
        self.assertEqual(ax.get_xlabel(), "Miles")
        self.assertEqual(ax._left_title.get_text(), "Kept title")
        self.assertEqual(ax.lines[0].get_label(), "only")
        plt.close(fig)

        omitted = PlotSpec("Distribution")
        fig, ax = ecdf([1, 2], spec=omitted)
        self.assertEqual(omitted.ylabel, "")
        self.assertEqual(ax.get_ylabel(), "Cumulative fraction of observations")
        plt.close(fig)

        theme = get_theme("slipware")
        fig, ax = ecdf(
            [[1, 2], [3, 4], [5, 6]],
            labels=["same", "same", "other"],
            series_slots=[2, 0, 2],
            series_keys=["late", "early", "also"],
            line_styles={"early": "dash", "inactive": "dot"},
            theme=theme,
        )
        self.assertEqual([line.get_color() for line in ax.lines], [theme.series[2], theme.series[0], theme.series[2]])
        self.assertEqual([line.get_linestyle() for line in ax.lines], ["-", "--", "-"])
        self.assertEqual([text.get_text() for text in ax.get_legend().get_texts()], ["same", "same", "other"])
        self.assertTrue(all(line.get_marker() == "None" for line in ax.lines))
        edged = replace(theme, series_edges=("#111111", "#222222"))
        plt.close(fig)
        fig, ax = ecdf([[1, 2], [3, 4]], theme=edged, series_slots=[1, 0])
        self.assertEqual(ax.lines[0].get_path_effects()[0]._gc["foreground"], "#222222")
        self.assertEqual(ax.lines[1].get_path_effects()[0]._gc["foreground"], "#111111")
        self.assertTrue(all(effect._gc["linewidth"] == 2.9 for line in ax.lines for effect in line.get_path_effects()[:1]))
        plt.close(fig)

        fig, ax = ecdf(np.array([[1.0, 2.0], [3.0, 4.0]]), labels=["row", "other"])
        self.assertEqual(len(ax.lines), 2)
        self.assertEqual([line.ecdf_sample_size for line in ax.lines], [2, 2])
        plt.close(fig)

    def test_ecdf_legend_is_a_marker_free_step(self) -> None:
        fig, ax = ecdf([[1, 1, 3], [4, 4, 4]], labels=["_nolegend_", "ties"])
        fig.canvas.draw()
        legend = ax.get_legend()
        self.assertEqual([text.get_text() for text in legend.get_texts()], ["_nolegend_", "ties"])
        samples = legend.get_lines()
        self.assertEqual(len(samples), 2)
        self.assertTrue(all(isinstance(sample, EcdfStep) for sample in samples))
        self.assertTrue(all(sample.get_marker() == "None" for sample in samples))
        for sample in samples:
            xy = sample.get_xydata()
            horizontal = any(np.isclose(xy[i, 1], xy[i + 1, 1]) and not np.isclose(xy[i, 0], xy[i + 1, 0])
                             for i in range(len(xy) - 1))
            vertical = any(np.isclose(xy[i, 0], xy[i + 1, 0]) and not np.isclose(xy[i, 1], xy[i + 1, 1])
                           for i in range(len(xy) - 1))
            self.assertTrue(horizontal and vertical)
            self.assertFalse(sample.get_path().should_simplify)
        self.assertEqual(len(ax.collections), 0)
        plt.close(fig)

    def test_ecdf_legend_refresh_keeps_the_staircase(self) -> None:
        def assert_staircase(sample) -> None:
            self.assertIsInstance(sample, EcdfStep)
            xy = sample.get_xydata()
            self.assertEqual(len(xy), 6)
            self.assertEqual(len(np.unique(np.round(xy[:, 1], decimals=6))), 3)
            self.assertEqual(sample.get_marker(), "None")

        def refreshed(follow) -> None:
            fig, ax = ecdf([[1, 3], [4]], labels=["_nolegend_", "B"])
            fig.canvas.draw()
            assert_staircase(ax.get_legend().get_lines()[0])
            body = ax.lines[0]
            follow(ax)
            fig.canvas.draw()
            legend = ax.get_legend()
            sample = legend.get_lines()[0]
            assert_staircase(sample)
            assert_staircase(legend.get_lines()[1])
            self.assertEqual(legend.get_texts()[0].get_text(), "_nolegend_")
            self.assertEqual(sample.get_color(), body.get_color())
            self.assertEqual(sample.get_linestyle(), body.get_linestyle())
            plt.close(fig)

        with self.subTest(route="line"):
            refreshed(lambda ax: line([1, 2], [0, 1], labels=["guide"], ax=ax))
        with self.subTest(route="scatter"):
            refreshed(lambda ax: scatter([1, 2], [0.1, 0.2], series=["p", "q"], ax=ax))

    def test_ecdf_rejects_unordered_row_metadata_before_axes(self) -> None:
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
            len(owned.collections), len(owned.patches), owned.get_title(),
        )
        rejected = (
            (lambda: ecdf([[1], [10]], labels={"short", "long"}, series_keys={"short", "long"},
                          line_styles={"short": "dash"}, ax=owned),
             r"ecdf\.labels: must be an ordered sequence"),
            (lambda: ecdf([[1], [10]], labels=["short", "long"], series_keys={"short", "long"},
                          line_styles={"short": "dash"}, ax=owned),
             r"ecdf\.series_keys: must be an ordered sequence"),
            (lambda: ecdf([[1], [10]], series_slots={0, 1}, ax=owned),
             r"ecdf\.series_slots: must be an ordered sequence"),
            (lambda: ecdf([[1], [10]], labels=frozenset({"short", "long"}), ax=owned),
             r"ecdf\.labels: must be an ordered sequence"),
        )
        for invoke, pattern in rejected:
            with self.subTest(pattern=pattern):
                self.assert_rejected_before_allocation(invoke, pattern)
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), [line.get_xydata().tolist() for line in owned.lines],
                len(owned.collections), len(owned.patches), owned.get_title(),
            ),
            before,
        )
        plt.close(fig)

        fig, ax = ecdf(
            [[1], [10]], labels=["short", "long"], series_keys=["short", "long"],
            line_styles={"short": "dash"},
        )
        self.assertEqual(ax.lines[0].get_label(), "short")
        self.assertEqual(ax.lines[0].get_linestyle(), "--")
        self.assertEqual(float(ax.lines[0].ecdf_jumps_x[0]), 1.0)
        self.assertEqual(ax.lines[1].get_label(), "long")
        self.assertEqual(ax.lines[1].get_linestyle(), "-")
        self.assertEqual(float(ax.lines[1].ecdf_jumps_x[0]), 10.0)
        plt.close(fig)

    def test_ecdf_docs_attribute_it_to_published_python_a8(self) -> None:
        files = (
            ROOT / "docs" / "package-python.md",
            ROOT / "docs" / "python-plotting.md",
            ROOT / "docs" / "getting-started.md",
            ROOT / "docs" / "README.md",
        )
        names = (
            "series_slots", "point_style", "series_styles", "draw_order",
            "legend_order", "shared_bins", 'stat="fraction"', "ecdf",
        )
        for path in files:
            text = path.read_text()
            collapsed = " ".join(text.split())
            with self.subTest(path=path.name):
                self.assertIn("0.9.0a8", collapsed)
                self.assertIn("published 0.9.0a7", collapsed)
                self.assertIn("There is no browser empirical CDF.", collapsed)
                self.assertNotRegex(collapsed, r"unpublished[^.]{0,80}0\.9\.0a8|0\.9\.0a8[^.]{0,80}unpublished")
                self.assertNotRegex(collapsed, r"published Python 0\.9\.0a7 includes[^.]*ecdf")
                self.assertNotRegex(collapsed, r"New in published a6[^.]*ecdf")
                for name in names:
                    self.assertIn(name, collapsed)
        readme = (ROOT / "docs" / "package-python.md").read_text()
        published = readme.split("Published in a7:", 1)[1].split("New in published 0.9.0a8", 1)[0]
        self.assertNotIn("ecdf", published)
        self.assertNotIn("empirical CDF", published)

    def test_ecdf_dense_svg_export_keeps_orthogonal_steps(self) -> None:
        import re
        from io import BytesIO
        import matplotlib

        def exported_step(fig, gid):
            output = BytesIO()
            with matplotlib.rc_context({"svg.fonttype": "none"}):
                fig.savefig(output, format="svg")
            text = output.getvalue().decode()
            match = re.search(rf'id="{gid}">\s*<path\b[^>]*\bd="([^"]+)"', text, re.S)
            self.assertIsNotNone(match, text[text.find(gid) - 40:text.find(gid) + 180] if gid in text else "gid missing")
            path = match.group(1)
            self.assertIsNone(re.search(r"[CQSTA]", path))
            numbers = [float(value) for value in re.findall(
                r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", path)]
            commands = re.findall(r"[ML]", path)
            self.assertEqual(len(numbers), 2 * len(commands))
            points = list(zip(numbers[0::2], numbers[1::2]))
            diagonals = [
                (left, right) for left, right in zip(points, points[1:])
                if abs(right[0] - left[0]) > 1e-3 and abs(right[1] - left[1]) > 1e-3
            ]
            return points, diagonals

        values = np.arange(1501, dtype=float)
        fig, ax = plt.subplots(figsize=(3, 2), dpi=72)
        # Keep the 3 x 2 inch geometry stress case without a clipped heading.
        ecdf(values, ax=ax, spec=PlotSpec(""))
        step = ax.lines[0]
        step.set_gid("ecdf-dense")
        fig.canvas.draw()
        self.assertFalse(step.get_path().should_simplify)
        transformed, _ = step._get_transformed_path().get_transformed_path_and_affine()
        self.assertFalse(transformed.should_simplify)
        self.assertEqual(len(transformed.vertices), 3002)
        self.assertEqual(len(np.unique(step.ecdf_jumps_x)), 1501)
        points, diagonals = exported_step(fig, "ecdf-dense")
        self.assertEqual(len(points), 3002)
        self.assertEqual(diagonals, [])
        plt.close(fig)

        fig, ax = ecdf(values)
        ax.lines[0].set_gid("ecdf-default")
        points, diagonals = exported_step(fig, "ecdf-default")
        self.assertEqual(len(points), 3002)
        self.assertEqual(diagonals, [])
        png = BytesIO()
        fig.savefig(png, format="png", dpi=72)
        self.assertGreater(len(png.getvalue()), 1000)
        plt.close(fig)

    def _focus_ring(self, ax):
        # Matplotlib 3.7 stores add_artist results on ax.artists. Matplotlib 3.11
        # stores them on ax._children. Both are visible from get_children().
        rings = [artist for artist in ax.get_children() if getattr(artist, "_figurestead_focus_rings", False)]
        self.assertEqual(len(rings), 1)
        return rings[0]

    def _exported_ring_diameter(self, fig, ring) -> tuple[float, float]:
        import re
        from io import BytesIO

        ring.set_gid("figurestead-focus-rings")
        output = BytesIO()
        fig.savefig(output, format="svg")
        text = output.getvalue().decode()
        start = text.find('id="figurestead-focus-rings"')
        self.assertGreaterEqual(start, 0)
        window = text[start:start + 5000]
        self.assertIn("stroke-width: 1.7", window)
        path = re.search(r'<path\b[^>]*\bd="([^"]+)"', window)
        self.assertIsNotNone(path)
        numbers = [float(value) for value in re.findall(
            r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?", path.group(1))]
        self.assertGreaterEqual(len(numbers), 4)
        self.assertEqual(len(numbers) % 2, 0)
        xs, ys = numbers[0::2], numbers[1::2]
        return max(xs) - min(xs), max(ys) - min(ys)

    def _contains_point(self, points, xy) -> bool:
        array = np.atleast_2d(np.asarray(points, dtype=float))
        return bool(array.size) and bool(np.any(np.all(np.isclose(array, xy, atol=1e-9), axis=1)))

    def test_scatter_focus_rings_mark_only_the_explicit_list(self) -> None:
        # Acceptance coordinates from the subset study. The list is written
        # here; it is not a bundled dataset, and nearby points stay unringed.
        hoosier, copper, grizzly = (8.6, 7.9), (9.3, 8.2), (9.8, 10.2)
        fremont, loveland = (12.2, 9.8), (10.6, 13.7)
        selected = (hoosier, copper, fremont)
        unselected = (grizzly, loveland)
        stations = (hoosier, copper, grizzly, fremont, loveland)
        label_position = (14.42, 7.38)
        label = "Ringed stations set new lows"
        focus = FocusAnnotation(label=label, observations=selected, label_position=label_position)
        as_array = FocusAnnotation(
            label=label, observations=np.array(selected), label_position=np.array(label_position),
        )
        self.assertEqual(as_array.observations, focus.observations)
        self.assertEqual(as_array.label_position, focus.label_position)
        xs, ys = zip(*stations)
        series = ["A", "A", "B", "A", "B"]

        def drawing(focus_argument):
            figure, axes = plt.subplots()
            axes.plot([0, 20], [0, 20], label="Guide")
            scatter(xs, ys, series=series, ax=axes, focus=focus_argument)
            return figure, axes

        def series_collections(axes):
            return [collection for collection in axes.collections
                    if not getattr(collection, "_figurestead_focus_rings", False)]

        plain_fig, plain = drawing(None)
        fig, ax = drawing(focus)
        self.assertEqual(ax.get_xlim(), plain.get_xlim())
        self.assertEqual(ax.get_ylim(), plain.get_ylim())
        self.assertEqual(tuple(ax.dataLim.bounds), tuple(plain.dataLim.bounds))
        plotted = series_collections(ax)
        self.assertEqual(len(plotted), len(plain.collections))
        self.assertEqual(
            [collection.get_offsets().tolist() for collection in plotted],
            [collection.get_offsets().tolist() for collection in plain.collections],
        )
        self.assertEqual(
            [collection.get_facecolors().tolist() for collection in plotted],
            [collection.get_facecolors().tolist() for collection in plain.collections],
        )
        self.assertEqual(
            [collection.get_sizes().tolist() for collection in plotted],
            [collection.get_sizes().tolist() for collection in plain.collections],
        )
        self.assertEqual(
            [text.get_text() for text in ax.get_legend().get_texts()],
            [text.get_text() for text in plain.get_legend().get_texts()],
        )
        self.assertEqual(
            [text.get_text() for text in ax.get_legend().get_texts()],
            ["Guide", "A", "B"],
        )
        ring = self._focus_ring(ax)
        face = np.asarray(ring.get_facecolor())
        self.assertTrue(face.size == 0 or bool(np.all(face[..., -1] == 0)))
        centers = np.asarray(ring.get_offsets(), dtype=float)
        np.testing.assert_allclose(centers, selected)
        for point in unselected:
            self.assertFalse(self._contains_point(centers, point))
        for point in stations:
            self.assertTrue(any(self._contains_point(collection.get_offsets(), point) for collection in plotted))
        from matplotlib.patches import PathPatch
        self.assertFalse(any(isinstance(artist, PathPatch) for artist in ax.get_children()))
        callouts = [text for text in ax.texts if text.get_text() == label]
        self.assertEqual(len(callouts), 1)
        callout = callouts[0]
        np.testing.assert_allclose(callout.xy, label_position)
        self.assertEqual(callout.get_ha(), "right")
        self.assertEqual(callout.get_va(), "center")
        self.assertIsNone(getattr(callout, "arrow_patch", None))
        fig.canvas.draw()
        before = ax.transData.transform(centers)
        fig.set_size_inches(11.4, 4.2)
        fig.canvas.draw()
        centers = np.asarray(ring.get_offsets(), dtype=float)
        np.testing.assert_allclose(centers, selected)
        after = ring.get_offset_transform().transform(centers)
        np.testing.assert_allclose(after, ax.transData.transform(centers))
        self.assertFalse(np.allclose(before, after))
        diameter = self._exported_ring_diameter(fig, ring)
        self.assertAlmostEqual(diameter[0], 13, places=6)
        self.assertAlmostEqual(diameter[1], 13, places=6)
        np.testing.assert_allclose(ax.transData.transform(callout.xy), ax.transData.transform(label_position))
        plt.close(fig)
        plt.close(plain_fig)

        # Dropping a ringed station from this call must not keep its ring.
        self.assert_rejected_before_allocation(
            lambda: scatter(
                [8.6, 9.3, 9.8, 10.6], [7.9, 8.2, 10.2, 13.7], focus=focus,
            ),
            r"scatter\.focus\.observations\[2\]: must be an observation in this scatter call",
        )
        kept_fig, kept = scatter(
            [8.6, 9.3, 12.2], [7.9, 8.2, 9.8], focus=focus,
        )
        kept_centers = np.asarray(self._focus_ring(kept).get_offsets(), dtype=float)
        np.testing.assert_allclose(kept_centers, selected)
        for point in unselected:
            self.assertFalse(self._contains_point(kept_centers, point))
        plt.close(kept_fig)

        # A caption may sit off the data. It does not expand limits, and the
        # ring still has to be one of this call's pairs.
        marked = FocusAnnotation(label="Here", observations=[(0, 1)], label_position=(80, -40))
        inside_fig, inside = scatter([0, 1], [1, 2])
        marked_fig, marked_ax = scatter([0, 1], [1, 2], focus=marked)
        self.assertEqual(inside.get_xlim(), marked_ax.get_xlim())
        self.assertEqual(inside.get_ylim(), marked_ax.get_ylim())
        self.assertEqual(tuple(inside.dataLim.bounds), tuple(marked_ax.dataLim.bounds))
        marked_ax.relim()
        marked_ax.autoscale_view()
        inside.relim()
        inside.autoscale_view()
        self.assertEqual(inside.get_xlim(), marked_ax.get_xlim())
        self.assertEqual(inside.get_ylim(), marked_ax.get_ylim())
        self.assertEqual(tuple(inside.dataLim.bounds), tuple(marked_ax.dataLim.bounds))
        np.testing.assert_allclose(self._focus_ring(marked_ax).get_offsets(), [(0, 1)])
        captions = [text for text in marked_ax.texts if text.get_text() == "Here"]
        self.assertEqual(len(captions), 1)
        np.testing.assert_allclose(captions[0].xy, (80, -40))
        plt.close(inside_fig)
        plt.close(marked_fig)

        from collections import deque

        exact = 2**53
        exact_fig, exact_ax = scatter(
            [0, exact], [0, 1],
            focus=FocusAnnotation(label="edge", observations=[(exact, 1)], label_position=(0, 0)),
        )
        np.testing.assert_allclose(self._focus_ring(exact_ax).get_offsets(), [(float(exact), 1.0)])
        plt.close(exact_fig)

        # 2**53 + 2 is an exact binary64 observation. Selecting it rings that pair.
        wider = exact + 2
        for xs, ys, pair in (
            ([0, wider], [0, 1], (wider, 1)),
            (np.array([0, wider], dtype=np.int64), np.array([0, 1], dtype=np.int64), (wider, 1)),
            ([0.0, wider], [0, 1], (wider, 1)),
            ([0, 1], [0, wider], (1, wider)),
            (deque([0.0, wider]), [0, 1], (wider, 1)),
        ):
            with self.subTest(pair=pair, xs=type(xs).__name__):
                wider_fig, wider_ax = scatter(
                    xs, ys,
                    focus=FocusAnnotation(label="Selected", observations=[pair], label_position=(0, 1)),
                )
                np.testing.assert_allclose(
                    self._focus_ring(wider_ax).get_offsets(), [(float(pair[0]), float(pair[1]))],
                )
                plt.close(wider_fig)

        # An exact neighbor stays selectable when another plotted integer only rounds to it.
        neighbor_fig, neighbor_ax = scatter(
            [exact, exact + 1], [1, 1],
            focus=FocusAnnotation(label="Selected", observations=[(exact, 1)], label_position=(0, 1)),
        )
        np.testing.assert_allclose(self._focus_ring(neighbor_ax).get_offsets(), [(float(exact), 1.0)])
        plt.close(neighbor_fig)
        mixed_fig, mixed_ax = scatter(
            [float(exact), exact + 1], [1, 1],
            focus=FocusAnnotation(label="Selected", observations=[(exact, 1)], label_position=(0, 1)),
        )
        np.testing.assert_allclose(self._focus_ring(mixed_ax).get_offsets(), [(float(exact), 1.0)])
        plt.close(mixed_fig)

    def test_scatter_focus_omission_preserves_single_point_and_rendering(self) -> None:
        xs, ys = [0, 1, 2, 3], [1, 0, 2, 1]
        default_fig, default = scatter(xs, ys, series=["A", "A", "B", "B"])
        explicit_fig, explicit = scatter(xs, ys, series=["A", "A", "B", "B"], focus=None)

        def state(ax):
            return (
                ax.get_xlim(), ax.get_ylim(), tuple(ax.dataLim.bounds),
                [collection.get_offsets().tolist() for collection in ax.collections],
                [collection.get_facecolors().tolist() for collection in ax.collections],
                [collection.get_sizes().tolist() for collection in ax.collections],
                [text.get_text() for text in ax.get_legend().get_texts()],
                [text.get_text() for text in ax.texts],
            )

        self.assertEqual(state(default), state(explicit))
        self.assertFalse(any(getattr(artist, "_figurestead_focus_rings", False) for artist in default.get_children()))
        plt.close(default_fig)
        plt.close(explicit_fig)

        single = FocusAnnotation(1, 0, "sweet spot", offset=(18.0, -6.0))
        self.assertIsNone(single.observations)
        self.assertIsNone(single.label_position)
        self.assertEqual(single.offset, (18.0, -6.0))
        self.assertEqual(FocusAnnotation(27, 0.76, "sweet spot").offset, (42.0, -22.0))
        with self.assertRaises(TypeError):
            FocusAnnotation()
        scatter_fig, scatter_ax = scatter(xs, ys, focus=single)
        line_fig, line_ax = line(xs, ys, focus=single)
        scatter_fig.canvas.draw()
        line_fig.canvas.draw()

        def callout(ax):
            texts = [text for text in ax.texts if text.get_text() == "sweet spot"]
            self.assertEqual(len(texts), 1)
            text = texts[0]
            return (
                tuple(np.round(text.xy, 6)),
                tuple(np.round(text.xyann, 6)),
                text.get_fontsize(),
                text.get_fontweight(),
                tuple(text.get_fontfamily()),
                text.get_ha(),
                text.arrow_patch is not None,
            )

        self.assertEqual(callout(scatter_ax), callout(line_ax))
        self.assertFalse(any(getattr(artist, "_figurestead_focus_rings", False) for artist in scatter_ax.get_children()))
        plt.close(scatter_fig)
        plt.close(line_fig)

    def test_scatter_focus_rejects_invalid_input_before_axes(self) -> None:
        from collections import deque

        selected = ((8.6, 7.9), (9.3, 8.2), (12.2, 9.8))
        n = 2**53
        rounded = FocusAnnotation(label="Selected", observations=[(n, 1)], label_position=(0, 1))
        rounded_y = FocusAnnotation(label="Selected", observations=[(1, n)], label_position=(0, 1))

        def group(**overrides):
            fields = {
                "label": "Ringed stations set new lows",
                "observations": selected,
                "label_position": (14.42, 7.38),
            }
            fields.update(overrides)
            return FocusAnnotation(**fields)
        rejected = (
            (lambda: group(observations={(8.6, 7.9), (9.3, 8.2)}), r"FocusAnnotation\.observations: must be an ordered sequence"),
            (lambda: group(observations=frozenset({(8.6, 7.9)})), r"FocusAnnotation\.observations: must be an ordered sequence"),
            (lambda: group(observations={(8.6, 7.9): "Hoosier"}), r"FocusAnnotation\.observations: must be an ordered sequence"),
            (lambda: group(observations=((i, i) for i in range(2))), r"FocusAnnotation\.observations: must be a list, tuple, or \(n, 2\) array"),
            (lambda: group(observations="8.6 7.9"), r"FocusAnnotation\.observations: must be a list, tuple, or \(n, 2\) array"),
            (lambda: group(observations=[]), r"FocusAnnotation\.observations: must contain at least one observation"),
            (lambda: group(observations=np.ma.array([[8.6, 7.9]], mask=[[False, False]])),
             r"FocusAnnotation\.observations: masked arrays are not currently supported"),
            (lambda: group(observations=[(8.6, math.nan)]), r"FocusAnnotation\.observations\[0\]\[1\]: must be a finite real number"),
            (lambda: group(observations=[(True, 7.9)]), r"FocusAnnotation\.observations\[0\]\[0\]: must be a finite real number"),
            (lambda: group(observations=[(8.6, 7.9, 1.0)]), r"FocusAnnotation\.observations\[0\]: must be a pair"),
            (lambda: group(label_position=None), r"FocusAnnotation\.label_position: an explicit observation list requires an author-chosen label position"),
            (lambda: FocusAnnotation(label="only", label_position=(1, 2)), r"FocusAnnotation\.label_position: a label position requires an explicit observation list"),
            (lambda: FocusAnnotation(8.6, 7.9, "both", observations=selected, label_position=(14.42, 7.38)),
             r"FocusAnnotation\.observations: an explicit list marks those observations and no others"),
            (lambda: group(label="  "), r"FocusAnnotation\.label: must be a non-empty string"),
            (lambda: scatter([0, 1], [1, 2], focus=[(8.6, 7.9)]), r"scatter\.focus: must be a FocusAnnotation"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(math.nan, 1, "peak")), r"scatter\.focus\.x: must be a finite real number"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(1, math.inf, "peak")), r"scatter\.focus\.y: must be a finite real number"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(True, 1, "peak")), r"scatter\.focus\.x: must be a finite real number"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(1, 2, "peak", offset=(True, -1))), r"scatter\.focus\.offset\[0\]: must be a finite real number"),
            (lambda: scatter(
                [0, 2], [0, 2],
                focus=FocusAnnotation(label="Selected station", observations=[(1, 1)], label_position=(1.5, 1.5)),
            ), r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: group(observations=[(2**53 + 1, 7.9)]),
             r"FocusAnnotation\.observations\[0\]\[0\]: must convert exactly to a finite binary64 plotting coordinate"),
            (lambda: group(label_position=(2**53 + 1, 1.0)),
             r"FocusAnnotation\.label_position\[0\]: must convert exactly to a finite binary64 plotting coordinate"),
            (lambda: group(observations=[(np.longdouble("1e400"), 1.0)]),
             r"FocusAnnotation\.observations\[0\]\[0\]: must be a finite real number"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(2**53 + 1, 1, "peak")),
             r"scatter\.focus\.x: must convert exactly to a finite binary64 plotting coordinate"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(0, 1, "peak", offset=(2**53 + 1, 0))),
             r"scatter\.focus\.offset\[0\]: must convert exactly to a finite binary64 plotting coordinate"),
            (lambda: scatter([0, 1], [1, 2], focus=FocusAnnotation(0, 1, "peak", offset=(np.longdouble("1e400"), 0))),
             r"scatter\.focus\.offset\[0\]: must be a finite real number"),
            (lambda: scatter([0, n + 1], [0, 1], focus=rounded),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter(np.array([0, n + 1], dtype=np.int64), np.array([0, 1], dtype=np.int64), focus=rounded),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter([0.0, n + 1], [0, 1], focus=rounded),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter([0, 1], [0, n + 1], focus=rounded_y),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter(np.array([0, 1], dtype=np.int64), np.array([0, n + 1], dtype=np.int64), focus=rounded_y),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter([0, 1], [0.0, n + 1], focus=rounded_y),
             r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
            (lambda: scatter(
                deque([0.0, n + 1]), [0, 1],
                focus=FocusAnnotation(label="Selected", observations=[(n, 1)], label_position=(0, 0)),
            ), r"scatter\.focus\.observations\[0\]: must be an observation in this scatter call"),
        )
        for invoke, pattern in rejected:
            with self.subTest(pattern=pattern):
                self.assert_rejected_before_allocation(invoke, pattern)

        fig, ax = plt.subplots()
        ax.plot([0, 1], [2, 3], label="Existing")
        ax.legend()
        ax.set(title="Caller-owned", xlim=(-2, 4), ylim=(-1, 6))
        before = (
            ax.get_xlim(), ax.get_ylim(), tuple(ax.dataLim.bounds), ax.get_title(),
            len(ax.lines), len(ax.collections), len(ax.artists), len(ax.texts),
            tuple(text.get_text() for text in ax.get_legend().get_texts()),
        )
        for invoke, pattern in (
            (lambda: scatter([8.6, 9.8], [7.9, 10.2], ax=ax, focus=FocusAnnotation(math.nan, 1, "peak")),
             r"scatter\.focus\.x"),
            (lambda: scatter([8.6, 9.8], [7.9, 10.2], ax=ax, focus=group(observations=set())),
             r"FocusAnnotation\.observations"),
            (lambda: line([0, 1], [1, 2], ax=ax, focus=group()),
             r"line\.focus: an explicit observation list is supported on scatter only"),
            (lambda: scatter(
                [0, 2], [0, 2], ax=ax,
                focus=FocusAnnotation(label="Selected station", observations=[(1, 1)], label_position=(1.5, 1.5)),
            ), r"scatter\.focus\.observations\[0\]"),
            (lambda: scatter(
                [0, 1], [1, 2], ax=ax,
                focus=FocusAnnotation(0, 1, "peak", offset=(np.longdouble("1e400"), 0)),
            ), r"scatter\.focus\.offset\[0\]"),
            (lambda: scatter([0, n + 1], [0, 1], ax=ax, focus=rounded),
             r"scatter\.focus\.observations\[0\]"),
            (lambda: scatter(np.array([0, n + 1], dtype=np.int64), [0, 1], ax=ax, focus=rounded),
             r"scatter\.focus\.observations\[0\]"),
            (lambda: scatter([0.0, n + 1], [0, 1], ax=ax, focus=rounded),
             r"scatter\.focus\.observations\[0\]"),
            (lambda: scatter([0, 1], [0, n + 1], ax=ax, focus=rounded_y),
             r"scatter\.focus\.observations\[0\]"),
            (lambda: scatter(
                deque([0.0, n + 1]), [0, 1], ax=ax,
                focus=FocusAnnotation(label="Selected", observations=[(n, 1)], label_position=(0, 0)),
            ), r"scatter\.focus\.observations\[0\]"),
        ):
            with self.subTest(pattern=pattern):
                self.assert_rejected_before_allocation(invoke, pattern)
                self.assertEqual(
                    (
                        ax.get_xlim(), ax.get_ylim(), tuple(ax.dataLim.bounds), ax.get_title(),
                        len(ax.lines), len(ax.collections), len(ax.artists), len(ax.texts),
                        tuple(text.get_text() for text in ax.get_legend().get_texts()),
                    ),
                    before,
                )
        contract = {"panels": [{"id": "p", "renderer": "scatter", "annotations": []}]}
        with self.assertRaisesRegex(ValueError, r"FocusAnnotation\.observations is supported on scatter only"):
            apply_scientific_pose(contract, focus={"p": group()})
        self.assertEqual(contract["panels"][0]["annotations"], [])
        posed = apply_scientific_pose(contract, focus={"p": FocusAnnotation(1, 2, "peak")})
        self.assertEqual(posed["panels"][0]["annotations"][0]["x"], 1)
        self.assertNotIn("observations", posed["panels"][0]["annotations"][0])
        plt.close(fig)

    def test_positional_metadata_rejects_sets_before_axes(self) -> None:
        """A set is not a position. Acceptance is the defect, whatever hash order does.

        The previous implementation passed these containers to ``list()``. A
        subclass that fails on iteration is the negative control for that path:
        rejection has to happen first. Sorting is not a repair.
        """

        class _UnreadableSet(set):
            def __iter__(self):
                raise AssertionError("positional metadata was iterated")

        class _UnreadableFrozen(frozenset):
            def __iter__(self):
                raise AssertionError("positional metadata was iterated")

        x, rows = [0, 1], [[1, 2], [9, 8]]
        matrix = [[1, 2], [3, 4]]
        containers = (
            ("set", set),
            ("frozenset", frozenset),
            ("set subclass", _UnreadableSet),
            ("frozenset subclass", _UnreadableFrozen),
        )
        fig, owned = plt.subplots()
        owned.plot([0, 1], [0, 1], color="black")
        owned.set_xlim(-3, -2)
        owned.set_ylim(-5, -4)
        owned.set_title("caller-owned")
        before = (
            owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
            owned.get_facecolor(), owned.get_title(),
            [artist.get_xydata().tolist() for artist in owned.lines],
            len(owned.collections), len(owned.patches), len(owned.texts),
            [tick.get_text() for tick in owned.get_xticklabels()],
            [tick.get_text() for tick in owned.get_yticklabels()],
        )

        def rejected(container):
            labels = container(["Measured", "Projected"])
            keys = container(["meas", "proj"])
            slots = container([0, 1])
            xlabels = container(["c0", "c1"])
            ylabels = container(["r0", "r1"])
            order = container(["early", "late"])
            return (
                ("line.labels", labels, "Measured", lambda labels=labels: line(
                    x, rows, labels=labels, ax=owned),
                 r"line\.labels: must be an ordered sequence"),
                ("line.series_keys", keys, "meas", lambda keys=keys: line(
                    x, rows, labels=["Measured", "Projected"],
                    series_keys=keys, line_styles={"proj": "dash"}, ax=owned),
                 r"line\.series_keys: must be an ordered sequence"),
                ("line.series_slots", slots, 0, lambda slots=slots: line(
                    x, rows, series_slots=slots, ax=owned),
                 r"line\.series_slots: must be an ordered sequence"),
                ("histogram.labels", labels, "Measured", lambda labels=labels: histogram(
                    [[1, 2], [9, 8]], labels=labels, ax=owned),
                 r"histogram\.labels: must be an ordered sequence"),
                ("heatmap.xlabels", xlabels, "c0", lambda xlabels=xlabels: heatmap(
                    matrix, xlabels=xlabels, ax=owned),
                 r"heatmap\.xlabels: must be an ordered sequence"),
                ("heatmap.ylabels", ylabels, "r0", lambda ylabels=ylabels: heatmap(
                    matrix, ylabels=ylabels, ax=owned),
                 r"heatmap\.ylabels: must be an ordered sequence"),
                ("strip_summary.order", order, "early", lambda order=order: strip_summary(
                    ["late", "early"], [9, 1], order=order, ax=owned),
                 r"strip_summary\.order: must be an ordered sequence of unique categories"),
            )

        for kind, container in containers:
            for field, payload, member, invoke, pattern in rejected(container):
                with self.subTest(kind=kind, field=field):
                    self.assertEqual(len(payload), 2)
                    self.assertIn(member, payload)
                    self.assert_rejected_before_allocation(invoke, pattern)
                    self.assertEqual(len(payload), 2)
                    self.assertIn(member, payload)
        self.assertEqual(
            (
                owned.get_xlim(), owned.get_ylim(), owned.get_xlabel(), owned.get_ylabel(),
                owned.get_facecolor(), owned.get_title(),
                [artist.get_xydata().tolist() for artist in owned.lines],
                len(owned.collections), len(owned.patches), len(owned.texts),
                [tick.get_text() for tick in owned.get_xticklabels()],
                [tick.get_text() for tick in owned.get_yticklabels()],
            ),
            before,
        )
        plt.close(fig)

    def test_positional_metadata_preserves_ordered_identity(self) -> None:
        """Written order stays attached through a real draw.

        Strip ``order`` moves whole categories. It does not rename a numeric row.
        Keyed ``line_styles`` and scatter ``series_slots`` stay mappings.
        """
        from figurestead import get_theme

        theme = get_theme("slipware")
        x, rows = [0, 1], [[1, 2], [9, 8]]

        fig, ax = line(x, rows)
        fig.canvas.draw()
        self.assertEqual(
            [(artist.get_label(), list(map(float, artist.get_ydata()))) for artist in ax.lines],
            [("series 1", [1.0, 2.0]), ("series 2", [9.0, 8.0])],
        )
        plt.close(fig)

        fig, ax = line(
            x, rows, labels=["Measured", "Projected"], series_keys=["meas", "proj"],
            series_slots=[1, 0], line_styles={"proj": "dash"},
        )
        fig.canvas.draw()
        self.assertEqual(
            [(artist.get_label(), artist.get_linestyle(), artist.get_color(),
              list(map(float, artist.get_ydata()))) for artist in ax.lines],
            [
                ("Measured", "-", theme.series[1], [1.0, 2.0]),
                ("Projected", "--", theme.series[0], [9.0, 8.0]),
            ],
        )
        plt.close(fig)

        for labels in (("Measured", "Projected"), np.array(["Measured", "Projected"])):
            with self.subTest(labels=type(labels).__name__):
                fig, ax = line(x, rows, labels=labels, series_keys=("meas", "proj"),
                               series_slots=np.array([0, 0]), line_styles={"meas": "dot"})
                fig.canvas.draw()
                self.assertEqual([artist.get_label() for artist in ax.lines], ["Measured", "Projected"])
                self.assertEqual([artist.get_linestyle() for artist in ax.lines], [":", "-"])
                self.assertEqual([artist.get_color() for artist in ax.lines], [theme.series[0], theme.series[0]])
                self.assertEqual(list(map(float, ax.lines[0].get_ydata())), [1.0, 2.0])
                self.assertEqual(list(map(float, ax.lines[1].get_ydata())), [9.0, 8.0])
                plt.close(fig)

        fig, ax = line(x, rows, labels=["_Measured", "Projected"])
        fig.canvas.draw()
        self.assertEqual([artist.get_label() for artist in ax.lines], ["_Measured", "Projected"])
        self.assertEqual(list(map(float, ax.lines[0].get_ydata())), [1.0, 2.0])
        plt.close(fig)

        fig, ax = histogram([[1, 2], [9, 8]], labels=["Measured", "Projected"])
        fig.canvas.draw()
        self.assertEqual(
            [text.get_text() for text in ax.get_legend().get_texts()],
            ["Measured · 1.5", "Projected · 8.5"],
        )
        plt.close(fig)

        fig, ax = heatmap([[1, 2], [3, 4]], xlabels=["c0", "c1"], ylabels=("r0", "r1"))
        fig.canvas.draw()
        self.assertEqual([tick.get_text() for tick in ax.get_xticklabels()], ["c0", "c1"])
        self.assertEqual([tick.get_text() for tick in ax.get_yticklabels()], ["r0", "r1"])
        plt.close(fig)

        fig, ax = strip_summary(["late", "early"], [9, 1])
        fig.canvas.draw()
        self.assertEqual([tick.get_text() for tick in ax.get_xticklabels()], ["late", "early"])
        plt.close(fig)

        fig, ax = strip_summary(["late", "early"], [9, 1], order=["early", "late"])
        fig.canvas.draw()
        self.assertEqual([tick.get_text() for tick in ax.get_xticklabels()], ["early", "late"])
        by_value = {}
        for collection in ax.collections:
            for xpos, ypos in collection.get_offsets():
                by_value[round(float(ypos))] = float(xpos)
        self.assertLess(by_value[1], 0.5)
        self.assertGreater(by_value[9], 0.5)
        plt.close(fig)

        fig, ax = scatter(
            [0, 1], [2, 9], series=["meas", "proj"], series_slots={"proj": 1, "meas": 0},
        )
        fig.canvas.draw()
        labelled = [artist.get_label() for artist in ax.collections
                    if getattr(artist, "_figurestead_authored_label", False)]
        self.assertEqual(labelled, ["meas", "proj"])
        plt.close(fig)

    def test_valid_call_succeeds_after_rejected_input(self) -> None:
        self.assert_rejected_before_allocation(
            lambda: histogram([[1, 2], [3, 4]], labels=["only"]), r"histogram\.labels"
        )
        fig, ax = line([0, 1, 2], [[0, 1, 0]])
        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(len(plt.get_fignums()), 1)
        plt.close(fig)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PythonPlotInputRegression)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.testsRun != 84:
        raise SystemExit(f"expected exactly 84 Python input-validation cases, ran {result.testsRun}")
    raise SystemExit(0 if result.wasSuccessful() else 1)
