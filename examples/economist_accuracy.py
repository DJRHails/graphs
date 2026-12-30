# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy", "scipy"]
# ///
"""Replica of *The Economist*'s "Is The Economist always wrong?".

A quadrant scatter: ~1,250 leader-column predictions, each scored 0-10 by an
LLM for accuracy (y) and for how far it sat from consensus (x). Two mid-scale
rules cut the plane into four readable quadrants, named by red reading cues at
the edges ("← Mainstream", "Bang on ↑") instead of by legend. One faded hue
carries the cloud; two ringed dots carry the anecdotes; a dashed black trend
over per-score averages carries the finding.

The dots were digitised from the published chart by inverting its alpha
blending into an overlap count and peeling off one disc at a time, so dense
areas keep their true weight. Dots hidden behind the original's annotations
are missing, which is why the averages are read off the chart rather than
recomputed from ``data/economist_accuracy.csv``.
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from matplotlib import patheffects
from scipy.interpolate import PchipInterpolator

from graphs import (
    C_GRID,
    C_LABEL_MUTED,
    C_RED,
    C_SPINE,
    finalize,
    save_chart,
    set_theme,
    subplots,
    x_axis_label,
    y_axis_label,
)

set_theme()

DATA = Path(__file__).resolve().parent / "data" / "economist_accuracy.csv"
with DATA.open(encoding="utf-8") as f:
    points = [(float(r["out_of_consensus"]), float(r["accuracy"])) for r in csv.DictReader(f)]
consensus, accuracy = np.array(points).T

# Mean accuracy at each whole out-of-consensus score, 0-8.
AVERAGES = [9.89, 8.13, 7.34, 6.40, 5.71, 5.88, 5.61, 5.33, 2.26]
TREND = [
    (0.25, 9.58), (0.52, 9.10), (0.97, 8.43), (1.48, 7.85), (2.00, 7.32), (2.57, 6.79),
    (3.19, 6.36), (3.76, 5.95), (4.14, 5.76), (4.75, 5.71), (5.42, 5.69), (6.13, 5.48),
    (6.73, 5.28), (7.04, 5.08), (7.27, 4.76), (7.44, 4.38), (7.62, 3.84),
]  # fmt: skip

# Headlines quoted from the paper are italic; Plex Sans Condensed ships no italic.
QUOTED = {"family": "IBM Plex Sans", "style": "italic", "fontsize": 8.5, "linespacing": 1.3}
HALO = [patheffects.withStroke(linewidth=2.6, foreground="white")]

fig, ax = subplots("daily", height=5.2)

ax.scatter(consensus, accuracy, s=10, color=C_RED, alpha=0.33, linewidths=0, zorder=2)

# Mid-scale rules make the quadrants; a pale frame closes them.
ax.axhline(5, color=C_LABEL_MUTED, linewidth=1.0, zorder=3)
ax.axvline(5, color=C_LABEL_MUTED, linewidth=1.0, zorder=3)

trend_x, trend_y = np.array(TREND).T
xs = np.linspace(trend_x[0], trend_x[-1], 200)
ax.plot(
    xs,
    PchipInterpolator(trend_x, trend_y)(xs),
    color=C_SPINE,
    linewidth=2.0,
    linestyle=(0, (3.2, 1.4)),
    path_effects=[patheffects.withStroke(linewidth=4.0, foreground="white")],
    zorder=5,
)
ax.scatter(
    range(len(AVERAGES)), AVERAGES, s=26, color=C_SPINE, edgecolors="white",
    linewidths=0.8, zorder=6, clip_on=False,
)  # fmt: skip
ax.scatter(
    [6.74, 2.0], [9.71, 1.33], s=72, color=C_RED, edgecolors=C_SPINE, linewidths=1.3, zorder=7
)


def note(x: float, y: float, text: str, **kwargs) -> None:
    """In-chart annotation with a white halo, so it reads over the cloud."""
    style = {"fontsize": 9, "color": C_SPINE, "ha": "center", "va": "center"} | kwargs
    ax.text(x, y, text, path_effects=HALO, zorder=8, **style)


note(6.98, 9.36, "Jan 2020", ha="left")
note(9.75, 8.55, "Will the Wuhan virus\nbecome a pandemic?", ha="right", **QUOTED)
note(2.0, 3.05, "May 2003")
note(2.0, 2.53, "Secret weapons", **QUOTED)
note(2.0, 2.01, "(Iraq war)")
note(1.35, 6.0, "Smoothed\ntrend", fontweight="medium", linespacing=1.25)
note(5.12, 6.5, "Averages", ha="left", fontweight="medium")
ax.annotate(
    "", xy=(5.09, 5.88), xytext=(5.35, 6.28), zorder=6,
    arrowprops={"arrowstyle": "-", "color": C_SPINE, "linewidth": 0.9,
                "connectionstyle": "arc3,rad=-0.4", "shrinkA": 0, "shrinkB": 0},
)  # fmt: skip

cue = {"color": C_RED, "fontweight": "medium", "fontsize": 9.5}
note(9.75, 6.5, "Bang on ↑", ha="right", **cue)
note(9.75, 3.35, "Way off ↓", ha="right", **cue)
note(2.45, 0.55, "← Mainstream", **cue)
note(7.45, 0.55, "Out on a limb →", **cue)

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_xticks([0, 10])
ax.set_yticks([0, 5, 10])
ax.grid(visible=False)
ax.tick_params(length=0)
x_axis_label(ax, "Out-of-consensus score", labelpad=-9)
y_axis_label(ax, "Accuracy score")

finalize(
    ax,
    title="Is The Economist always wrong?",
    descriptor="Predictions in The Economist leaders, 2000-26\n"
    "Accuracy and out-of-consensus rating scored by an LLM",
    source="Sources: GPT 5.5; The Economist",
    autoscale_y=False,
    y_labels="ticks",
)
for spine in ax.spines.values():
    spine.set(visible=True, color=C_GRID, linewidth=1.0)

save_chart(__file__)
