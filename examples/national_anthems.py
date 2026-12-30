# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy"]
# ///
"""Replica of *The Economist*'s "Not all fun and games".

A bubble scatter where a weak trend and a few characters share the stage: each
World Cup team's anthem by year of adoption (x), violence-related words per 100
(y) and length in words (area). The eight named anthems are solid with a dark
outline; the other 36 are the same hue at low opacity, so they build density
where they overlap without asking to be read one by one.

Values are read off the published chart. Overlapping bubbles were separated by
turning the translucent red into an overlap count and fitting circles to it;
a few anthems with no violent words sit on top of each other at zero and can't
be told apart, so the total falls short of the tournament's 48 teams.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphs import (
    C_LABEL_MUTED,
    C_RED,
    C_SPINE,
    finalize,
    footnotes,
    save_chart,
    set_theme,
    subplots,
    x_axis_label,
)

set_theme()

# (adoption year, violent words per 100, bubble radius in reference pixels).
# The original has no size key, so radii are relative: area is anthem length.
NAMED = {
    "England*": (1745, 1.29, 25),
    "Uruguay": (1848, 5.16, 57),
    "France": (1879, 8.68, 42),
    "Portugal": (1911, 10.47, 28),
    "US": (1931, 3.06, 36),
    "Mexico": (1943, 7.14, 42),
    "Tunisia": (1987, 6.81, 30),
    "Scotland†": (1990, 5.29, 25),
}
OTHERS = [
    (1846, 4.21, 45), (1893, 2.35, 18), (1900, 2.46, 21.5), (1904, 2.45, 32), (1920, 1.91, 50.5),
    (1921, 2.15, 41.5), (1922, 1.71, 32.5), (1925, 0.50, 27.5), (1932, 2.11, 47.5),
    (1946, 1.83, 24.5), (1948, 1.67, 45), (1948, 0.57, 25.5), (1960, 1.82, 38), (1960, 1.18, 39.5),
    (1962, 4.45, 37.5), (1970, 2.16, 18.5), (1970, 1.00, 27), (1977, 2.35, 28), (1978, 1.44, 23),
    (1979, 1.14, 25.5), (1981, 0.49, 28), (1984, 0, 13.5), (1990, 2.33, 18), (1990, 1.75, 14.5),
    (1990, 0, 16), (1993, 0, 20), (1993, 0, 12), (1996, 0, 17), (1996, 0.90, 18),
    (1997, 0.88, 22.5), (1997, 1.24, 17.5), (2004, 2.76, 28.5), (2012, 0.86, 21), (2018, 0, 15.5),
    (2019, 3.28, 38.5), (2021, 0, 20.5),
]  # fmt: skip
TREND = [(1745, 5.47), (2021, 1.27)]

# Label position (year, value) and alignment, placed by hand around the bubbles.
LABELS = {
    "England*": (1755, 1.9, "left"),
    "Uruguay": (1839, 6.9, "right"),
    "France": (1882, 10.15, "right"),
    "Portugal": (1925, 11.0, "left"),
    "US": (1924, 4.35, "right"),
    "Mexico": (1925, 6.65, "right"),
    "Tunisia": (1994, 7.75, "left"),
    "Scotland†": (1997, 4.65, "left"),
}

POINTS_PER_PIXEL = 0.27  # reference pixels → points at this figure width


def area(radius: float) -> float:
    """Marker area (points²) for a radius in reference pixels."""
    return (2 * radius * POINTS_PER_PIXEL) ** 2


fig, ax = subplots("daily", height=4.8)

x, y, r = zip(*OTHERS)
ax.scatter(
    x, y, s=[area(v) for v in r], color=C_RED, alpha=0.3, linewidths=0, zorder=3, clip_on=False
)
ax.plot(*zip(*TREND), color=C_RED, linewidth=1.8, linestyle=(0, (3.4, 1.3)), zorder=4)
x, y, r = zip(*NAMED.values())
ax.scatter(x, y, s=[area(v) for v in r], color=C_RED, edgecolors=C_SPINE, linewidths=1.0, zorder=5)
for name, (lx, ly, ha) in LABELS.items():
    ax.text(lx, ly, name, ha=ha, va="center", fontsize=9.5, color=C_SPINE, zorder=6)

# The size note sits on the top gridline and masks it, as in the original.
ax.text(
    1733, 11.55, "Circle size = anthem\nlength, words", fontsize=9, fontweight="medium",
    color=C_LABEL_MUTED, va="center", linespacing=1.3, zorder=6,
    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
)  # fmt: skip

ax.set_xlim(1733, 2045)
ax.set_ylim(0, 12.9)
ax.set_yticks([0, 3, 6, 9, 12])
ax.set_xticks([1750, 1800, 1850, 1900, 1950, 2021])
ax.set_xticklabels(["1750", "1800", "50", "1900", "50", "2021"])
ax.set_xticks([t for t in range(1750, 2021, 10)], minor=True)
ax.tick_params(axis="x", which="major", length=6)
ax.tick_params(axis="x", which="minor", length=3.5, width=0.7, color=C_SPINE)
x_axis_label(ax, "Year of adoption‡")

finalize(
    ax,
    title="Not all fun and games",
    descriptor="FIFA World Cup 2026 national anthems, violence-related words per 100 words",
    autoscale_y=False,
)
footnotes(
    fig,
    "*“God Save the King”   †“Flower of Scotland”",
    "‡Includes official modifications; approximate where never officially adopted",
    source="Sources: nationalanthems.info; press reports; The Economist",
)

save_chart(__file__)
