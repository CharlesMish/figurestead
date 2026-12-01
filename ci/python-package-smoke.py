"""Smoke the installed Figurestead wheel, never the source tree."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import os
from pathlib import Path
import tempfile

os.environ.setdefault("MPLBACKEND", "Agg")

from figurestead import ecdf, heatmap, histogram, line, render, scatter, strip_summary


parser = argparse.ArgumentParser()
parser.add_argument("--expected-version", required=True)
args = parser.parse_args()


def png(figure, path: Path) -> str:
    figure.savefig(path, dpi=100)
    payload = path.read_bytes()
    if not (payload.startswith(b"\x89PNG\r\n\x1a\n") and len(payload) > 1000):
        raise SystemExit(f"packed Python smoke PNG failed: {path.name}")
    return hashlib.sha256(payload).hexdigest()


if importlib.metadata.version("figurestead") != args.expected_version:
    raise SystemExit(f"packed Python version was not {args.expected_version}")

with tempfile.TemporaryDirectory(prefix="figurestead-packed-smoke-") as temporary:
    root = Path(temporary)
    digests = {}
    figure, _ = line([0, 1, 2], [[0, 1, 0], [1, 0, 1]], labels=["a", "b"], series_slots=[0, 1])
    digests["line"] = png(figure, root / "line.png")
    figure, _ = scatter(
        [0, 1, 2, 3], [0, 1, 0, 1],
        series=["a", "a", "b", "b"],
        series_slots={"a": 0, "b": 1},
        point_style={"marker": "square", "size": 20},
        series_styles={"b": {"marker": "triangle", "alpha": 0.8}},
        draw_order=["a", "b"],
        legend_order=["b", "a"],
    )
    digests["scatter"] = png(figure, root / "scatter.png")
    figure, _ = strip_summary(
        ["g", "g", "h", "h"], [0, 1, 2, 3],
        series=["a", "b", "a", "b"],
        series_slots={"a": 0, "b": 1},
        point_style={"size": 16},
        draw_order=["b", "a"],
        legend_order=["a", "b"],
    )
    digests["strip"] = png(figure, root / "strip.png")
    figure, _ = histogram([[0, 2], [10, 14]], bins=2, shared_bins=True, stat="fraction", labels=["a", "b"])
    digests["histogram"] = png(figure, root / "histogram.png")
    figure, _ = heatmap([[0.0, 1.0], [1.0, 0.0]])
    digests["heatmap"] = png(figure, root / "heatmap.png")
    figure, _ = ecdf([[1, 1, 3, 6], [4, 4, 4]], labels=["left", "right"], series_slots=[0, 1])
    digests["ecdf"] = png(figure, root / "ecdf.png")
    figure, _ = render("ecdf", values=[1, 1, 3, 6])
    digests["render_ecdf"] = png(figure, root / "render-ecdf.png")

if len(digests) != 7:
    raise SystemExit(f"expected exactly 7 packed Python figures, executed {len(digests)}")
print({
    "suite": "python-packed-smoke",
    "expectedCaseCount": 7,
    "executedCaseCount": len(digests),
    "pngSha256": digests,
    "result": "PASS",
})
