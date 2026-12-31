# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy"]
# ///
"""Replica of *The Economist*'s "Friends with benefits".

A hub-and-spoke diagram of who Nvidia has tied itself to. Three codes, each on
its own channel, so they stack without a legend per combination: fill hue is
the kind of partner, a dotted outline marks an equity stake, and a black pill
carries the dollar value of a guarantee or purchase commitment, in the hub's
own black. Partners sit in staggered rows so fifteen equal circles fit a
narrow column with every spoke still traceable to the hub.

Circles are deliberately NOT sized by value: most stakes have no published
figure, so size would imply a comparison the data can't support.
"""

import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from matplotlib.patches import Circle, Rectangle

from graphs import (
    C_SPINE,
    concept_colors,
    finalize,
    footnotes,
    label_mask,
    save_chart,
    set_theme,
    subplots,
)

set_theme()

KIND_FILL = concept_colors(
    {"AI labs": "#F9E1B0", "Neoclouds": "#EBAB94", "Financial firms": "#9AB1DB"}
)
KIND_INK = concept_colors(
    {"AI labs": "#C77F1E", "Neoclouds": "#bf352b", "Financial firms": "#2E4494"}
)
C_SPOKE = "#9A9A9A"


class Partner(NamedTuple):
    """One counterparty: where it sits, what kind it is, and the deal terms."""

    name: str
    kind: str
    column: int  # 0-4, left to right
    row: int  # 0-5, top to bottom; odd columns take odd rows
    equity: bool
    commitment: str = ""


PARTNERS = [
    Partner("xAI", "AI labs", 0, 0, True),
    Partner("CoreWeave", "Neoclouds", 2, 0, True, "$6.3bn"),
    Partner("Wall Street\nfunds*", "Financial firms", 4, 0, False, "$125bn"),
    Partner("OpenAI", "AI labs", 1, 1, True, "$105bn"),
    Partner("IREN", "Neoclouds", 3, 1, True, "$3.4bn"),
    Partner("Safe Super-\nintelligence", "AI labs", 0, 2, True),
    Partner("Anthropic", "AI labs", 2, 2, True),
    Partner("Firmus", "Neoclouds", 4, 2, True),
    Partner("Naver", "Neoclouds", 1, 3, True),
    Partner("Sharon AI", "Neoclouds", 3, 3, False, "$4.9bn"),
    Partner("Nebius", "Neoclouds", 0, 4, True),
    Partner("Nscale", "Neoclouds", 2, 4, True, "$0.9bn"),
    Partner("Lambda", "Neoclouds", 4, 4, True, "$1.5bn"),
    Partner("Crusoe", "Neoclouds", 1, 5, True),
    Partner("Hut 8", "Neoclouds", 3, 5, False, "$50bn"),
]

# Layout in the reference's own units; y grows downwards.
HUB, HUB_RADIUS = (477, 441), 144
RADIUS = 105
FIRST_ROW, ROW_STEP = 791, 178
FIRST_COLUMN, COLUMN_STEP = 155, 161
RING_DOTS = 42


def centre(p: Partner) -> tuple[float, float]:
    """Partner's circle centre."""
    return FIRST_COLUMN + COLUMN_STEP * p.column, FIRST_ROW + ROW_STEP * p.row


fig, ax = subplots("daily", height=8.8)
ax.set_xlim(34, 916)
ax.set_ylim(1812, 198)
ax.set_xticks([])
ax.set_yticks([])
ax.set_aspect("equal")
ax.set_axis_off()


def dotted_ring(x: float, y: float, radius: float, dots: int, size: float) -> None:
    """Equity-stake outline: evenly spaced dots, so no dash seam shows."""
    angle = np.linspace(0, 2 * np.pi, dots, endpoint=False)
    ax.scatter(x + radius * np.cos(angle), y + radius * np.sin(angle), s=size,
               color=C_SPINE, linewidths=0, zorder=4)  # fmt: skip


def pill(x: float, y: float, width: float, height: float, text: str = "") -> None:
    """Black commitment pill, optionally carrying its value."""
    end = height / 2
    ax.add_patch(
        Rectangle(
            (x - width / 2 + end, y - end),
            width - height,
            height,
            facecolor=C_SPINE,
            linewidth=0,
            zorder=6,
        )
    )
    for side in (-1, 1):
        ax.add_patch(
            Circle((x + side * (width / 2 - end), y), end, facecolor=C_SPINE, linewidth=0, zorder=6)
        )
    ax.text(
        x,
        y,
        text,
        color="white",
        fontsize=8.5,
        fontweight="medium",
        ha="center",
        va="center",
        zorder=7,
    )


for p in PARTNERS:
    x, y = centre(p)
    ax.plot([HUB[0], x], [HUB[1], y], color=C_SPOKE, linewidth=0.9, zorder=1)
    ax.add_patch(Circle((x, y), RADIUS, facecolor=KIND_FILL[p.kind], linewidth=0, zorder=3))
    ax.text(
        x,
        y,
        p.name,
        fontsize=9,
        color=C_SPINE,
        ha="center",
        va="center",
        linespacing=1.25,
        zorder=5,
    )
    if p.equity:
        dotted_ring(x, y, RADIUS, RING_DOTS, 7)
    if p.commitment:
        pill(x + 3, y + 92, 132, 64, p.commitment)

ax.add_patch(Circle(HUB, HUB_RADIUS, facecolor=C_SPINE, linewidth=0, zorder=3))
for dy, text, weight in (
    (-54, "Nvidia", "bold"),
    (0, "Exposure", "normal"),
    (54, "$297bn", "normal"),
):
    ax.text(
        HUB[0],
        HUB[1] + dy,
        text,
        color="white",
        fontsize=11,
        fontweight=weight,
        ha="center",
        va="center",
        zorder=5,
    )

# Kind headings sit over the first row and mask the spokes behind them.
for x, kind in ((155, "AI labs"), (477, "Neoclouds"), (782, "Financial firms")):
    ax.text(
        x, 642, kind, color=KIND_INK[kind], fontsize=11, fontweight="bold",
        ha="center", va="center", zorder=2,
        bbox=label_mask(),
    )  # fmt: skip

# Key for the two deal codes.
pill(70, 218, 68, 28)
ax.text(
    122, 218, "Backstop guarantees & purchase commitments", fontsize=9, color=C_SPINE, va="center"
)
dotted_ring(70, 281, 21, 8, 7)
ax.text(122, 281, "Equity stakes", fontsize=9, color=C_SPINE, va="center")

finalize(
    ax,
    title="Friends with benefits",
    descriptor="Selected Nvidia chip-purchase deals, 2023-26",
    y_axis_right=False,
    autoscale_y=False,
    zero_rule=False,
    y_labels="ticks",
)
footnotes(
    fig,
    "*Apollo, BlackRock, Blackstone, Brookfield, Goldman Sachs and KKR",
    source="Sources: Press reports; The Financial Times; The Economist",
)

save_chart(__file__)
