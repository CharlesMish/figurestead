"""Exact observation ownership for Python scatter companions."""

from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import unittest

os.environ.setdefault("MPLBACKEND", "Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import numpy as np

from figurestead import FocusAnnotation, scatter, scatter_membership, validate_scatter_membership


class ScatterMembershipTests(unittest.TestCase):
    def setUp(self):
        # Synthetic, interleaved rows with two mixed-series ties.
        self.inputs = dict(x=[3.8, 4.2, 5.0, 4.2, 3.8], y=[10.3, 14.8, 16, 14.8, 10.3],
                           row_ids=["sep06", "sep30", "oct01", "oct10", "nov02"],
                           series=["A", "A", "B", "B", "B"])
        self.table = scatter_membership(**self.inputs)

    def test_location_and_member_order_and_export(self):
        expected = [
            {"x": 3.8, "y": 10.3, "count": 2, "members": [
                {"index": 0, "row_id": "sep06", "series": "A"},
                {"index": 4, "row_id": "nov02", "series": "B"}]},
            {"x": 4.2, "y": 14.8, "count": 2, "members": [
                {"index": 1, "row_id": "sep30", "series": "A"},
                {"index": 3, "row_id": "oct10", "series": "B"}]},
            {"x": 5.0, "y": 16.0, "count": 1, "members": [
                {"index": 2, "row_id": "oct01", "series": "B"}]},
        ]
        self.assertEqual(self.table, expected)
        saved = json.loads(json.dumps(self.table, allow_nan=False))
        validate_scatter_membership(saved, **self.inputs)
        self.inputs["row_ids"][0] = "changed"
        self.assertEqual(self.table, expected)
        with self.assertRaisesRegex(ValueError, "row_id"):
            validate_scatter_membership(saved, **self.inputs)

    def test_swap_preserving_counts_groups_and_date_multiset_fails(self):
        bad = deepcopy(self.table)
        a, b = (p["members"][0] for p in bad[:2])
        a["row_id"], b["row_id"] = b["row_id"], a["row_id"]

        def identities(table):
            return Counter((m["row_id"], m["series"]) for p in table for m in p["members"])

        self.assertEqual(identities(bad), identities(self.table))
        with self.assertRaisesRegex(ValueError, "row_id"):
            validate_scatter_membership(bad, **self.inputs)

    def test_corruptions_including_compensating_duplicate(self):
        for field, value in [("row_id", "sep30"), ("series", "B"), ("index", 2),
                             ("index", False), ("extra", None)]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                bad = deepcopy(self.table)
                bad[0]["members"][0][field] = value
                validate_scatter_membership(bad, **self.inputs)
        for field, value in [("x", 3.80001), ("count", True), ("members", []), ("y", None)]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                bad = deepcopy(self.table)
                bad[-1][field] = value
                validate_scatter_membership(bad, **self.inputs)
        for table in [self.table[:-1], self.table[::-1], None]:
            with self.assertRaises(ValueError):
                validate_scatter_membership(table, **self.inputs)

    def test_signed_zero_nearby_locations_and_anonymous_rows(self):
        x = np.array([-0., +0., 0., np.nextafter(0., 1.)])
        ids = np.array(["a", "b", "c", "d"])
        table = scatter_membership(x, (1, 1, 1, 1), row_ids=ids)
        self.assertEqual([p["count"] for p in table], [3, 1])
        self.assertIsNone(table[0]["members"][0]["series"])
        self.assertEqual(table[1]["x"], x[-1])
        validate_scatter_membership(json.loads(json.dumps(table)), x, [1] * 4, row_ids=ids)

    def test_reject_invalid_rows_without_allocating_axes(self):
        before = plt.get_fignums()
        for name, bad in [
            ("x", [float(2**53), 2**53 + 1]), ("y", [np.uint64(2**63 + 1), 1]),
            ("x", [True, 1]), ("y", [0, np.nan]), ("y", [1, np.inf]),
            ("x", [1, np.ma.array(2, mask=False)]), ("x", np.ma.array([1, 2])),
            ("series", ["A", "A\0"]), ("series", [0, "0"]), ("series", ["A"]),
            ("row_ids", [1, "1"]), ("row_ids", ["1", "1"]), ("row_ids", ["A", " "]),
            ("row_ids", iter(["a", "b"])), ("row_ids", {"a": 1, "b": 2}),
            ("row_ids", {"a", "b"}), ("row_ids", np.array([["a", "b"]])),
        ]:
            with self.subTest(name=name, bad=bad), self.assertRaisesRegex(ValueError, "scatter_membership"):
                inputs = dict(x=[1, 2], y=[3, 4], row_ids=["a", "b"])
                inputs[name] = bad
                scatter_membership(**inputs)
        self.assertEqual(plt.get_fignums(), before)

    def test_one_ring_per_exact_tie_across_series(self):
        ties = [(p["x"], p["y"]) for p in self.table if p["count"] > 1]
        focus = FocusAnnotation(observations=ties, label="Exact ties", label_position=(4.5, 13))
        fig, ax = scatter(self.inputs["x"], self.inputs["y"], series=self.inputs["series"],
                          draw_order=["B", "A"], focus=focus)
        self.addCleanup(plt.close, fig)
        fig.canvas.draw()
        rings = [c for c in ax.collections if getattr(c, "_figurestead_focus_rings", False)]
        self.assertEqual(len(rings), 1)
        np.testing.assert_array_equal(rings[0].get_offsets(), [(3.8, 10.3), (4.2, 14.8)])


if __name__ == "__main__":
    unittest.main()
