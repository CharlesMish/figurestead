"""Compare unequal samples without hiding exclusions (Python 0.9.0a8+).

Run python examples/python-histogram-fractions.py --output-dir ./figures
The waiting times are synthetic. The final bin includes its right edge.
"""
import argparse
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figurestead import PlotSpec, get_theme, histogram, save_figure


EDGES = [0, 5, 10, 15, 20]
SAMPLES = [
    ("Morning", [1, 2, 5, 5, 7, 8, 9, 12, 16, 20]),
    ("Evening", [1, 6, 6, 14, 21]),
]


def compare():
    theme = get_theme("slipware")
    fig, axes = plt.subplots(2, 1, figsize=(9.2, 7.6), sharex=True, sharey=True)
    fig.subplots_adjust(left=.115, right=.96, top=.79, bottom=.21, hspace=.97)
    fig.suptitle("The shorter median hides the longest wait", x=.115, y=.955, ha="left",
                 fontsize=18, color=theme.label)
    fig.text(.115, .9, "Synthetic data. One evening wait lasted 21 minutes. The median lines include every wait.",
             color=theme.secondary, fontsize=10)
    for ax, (label, sample) in zip(axes, SAMPLES):
        title = f"{label}    /    n = {len(sample)}    /    median {median(sample):g} min"
        histogram(sample, bins=EDGES, labels=[label], stat="fraction", ax=ax,
                  theme="slipware", spec=PlotSpec(title=title, ylabel="Share of all waits",
                                                 signature=""))
        ax.tick_params(labelbottom=True)
        ax.set_xticks(EDGES)
        ax.set_yticks([0, .2, .4, .6])
    # Sharing limits does not give separate histogram calls common bins.
    # Supply EDGES explicitly above, and include both medians in the view.
    axes[0].set_xlim(EDGES[0], EDGES[-1])
    axes[0].set_ylim(0, .6)
    axes[-1].set_xlabel("Waiting time (minutes)")
    return fig, axes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = compare()
    # Independent hand counts. The evening's 21-minute wait stays in n.
    for ax, expected, middle in zip(axes, [[.2, .5, .1, .2], [.2, .4, .2, 0]], [7.5, 6]):
        vertices = ax.patches[0].get_xy()
        np.testing.assert_allclose(vertices[1:9:2, 0], EDGES[:-1])
        np.testing.assert_allclose(vertices[2:10:2, 0], EDGES[1:])
        np.testing.assert_allclose(vertices[1:9:2, 1], expected)
        np.testing.assert_allclose(ax.lines[0].get_xdata(), [middle, middle])
        np.testing.assert_allclose(ax.get_xlim(), [0, 20])
        np.testing.assert_allclose(ax.get_ylim(), [0, .6])
    for suffix in ("png", "svg"):
        save_figure(fig, out / f"histogram-fractions.{suffix}", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
