"""Compare signed prediction errors on a fixed domain, with explicit gaps.

Run from a checkout after installing the package.
    python examples/python-diverging-matrix.py --output-dir ./figures
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figurestead import PlotSpec, save_figure
from figurestead.extensions.matrix import categorical_matrix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Synthetic mean errors in degrees Celsius. Each row uses the same limits.
    hours = ["06:00", "09:00", "12:00", "15:00", "18:00", "21:00"]
    errors = {
        "Coast": [-2.0, -1.2, -0.5, 0.0, 0.2, 0.8],
        "Hills": [-0.9, None, -0.3, 0.1, 0.6, 1.2],
        "Valley": [None, 0.0, 0.4, 0.7, 1.3, 2.0],
    }
    cells = []
    for region, row in errors.items():
        for hour, value in zip(hours, row, strict=True):
            cell = {"x": hour, "y": region, "value": value}
            if value is None:
                cell["status"] = "insufficient" if region == "Hills" else "missing"
            else:
                cell["label"] = f"{value:+.1f}" if value else "0.0"
            cells.append(cell)
    data = {
        "xCategories": hours, "yCategories": list(errors), "cells": cells,
        "valueScale": {"domain": [-2, 2], "label": "Mean error (°C)"},
    }
    fig, ax = categorical_matrix(
        data, diverging_center=0,
        spec=PlotSpec(
            title="Every region had a warm bias by evening",
            subtitle="Forecast minus observation at each local hour. Positive values mean the forecast was too warm.",
            xlabel="Local time", note="Synthetic example. Zero means the forecast and observation agree on average.",
        ),
    )
    assert ax.images[0].norm(0) == .5
    for extension in ("png", "svg"):
        save_figure(fig, args.output_dir / f"diverging-matrix.{extension}", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
