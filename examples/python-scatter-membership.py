"""Write a scatter with rings and its complete observation table.

Run against an installed Figurestead with
    python examples/python-scatter-membership.py --output-dir ./figures
The readings and station names are invented.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figurestead import (
    FocusAnnotation, PlotSpec, save_figure, scatter,
    scatter_membership, validate_scatter_membership,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)

    # Keep stable IDs through sorting or filtering. The index in the table
    # refers to the input order of this particular plot.
    readings = [
        ("N03", "North", 1.2, 4), ("S04", "South", 2.4, 7),
        ("N07", "North", 4.0, 11), ("S08", "South", 2.0, 5),
        ("N09", "North", 2.4, 7), ("N11", "North", 3.2, 8),
        ("S14", "South", 4.0, 11), ("S18", "South", 5.6, 13),
        ("N23", "North", 4.0, 11), ("S24", "South", 4.8, 9),
    ]
    ids, stations, means, peaks = zip(*readings)
    table = scatter_membership(means, peaks, row_ids=ids, series=stations)
    companion = out / "scatter-membership.json"
    companion.write_text(json.dumps(table, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    # Verify the saved copy against the original columns, even if a swap
    # would preserve every count and both ring positions.
    validate_scatter_membership(json.loads(companion.read_text(encoding="utf-8")),
                                means, peaks, row_ids=ids, series=stations)

    ties = [(p["x"], p["y"]) for p in table if p["count"] > 1]
    fig, ax = plt.subplots(figsize=(8.8, 5.4))
    fig.subplots_adjust(left=0.12, right=0.94, top=0.80, bottom=0.25)
    scatter(means, peaks, series=stations, theme="slipware", ax=ax,
            series_styles={"North": {"marker": "square", "size": 48},
                           "South": {"marker": "circle", "size": 20}},
            spec=PlotSpec("Ten readings at seven distinct wind pairs",
                          "Synthetic wind measurements from two stations",
                          xlabel="Mean wind speed (m/s)", ylabel="Peak wind speed (m/s)",
                          note="At (2.4, 7) each station contributes one reading. At (4, 11) North contributes two and South one."),
            focus=FocusAnnotation(observations=ties, label="Outer rings mark exact ties",
                                  label_position=(3.45, 12.4)) if ties else None)
    for suffix in ("png", "svg"):
        save_figure(fig, out / f"scatter-membership.{suffix}", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
