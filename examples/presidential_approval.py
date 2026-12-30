# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy", "scipy"]
# ///
"""Replica of *The Economist*'s "How is the president doing?".

One noisy present-day series against two smoothed precedents. Trump II keeps
its weekly polls as faded dots under a heavy trend line, so the reader sees
both the scatter and the direction; Biden and Trump I are thin lines only,
aligned to the same point in their terms. Everything below zero is tinted and
the zero line is named on both sides ("Approve" / "Disapprove"), so the sign
of net approval needs no explaining.

Values are read off the published chart: one dot per weekly poll, plus points
along each smoothed line.
"""

import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.dates as mdates
import numpy as np
from matplotlib import patheffects
from scipy.interpolate import CubicSpline

from graphs import (
    C_LABEL_MUTED,
    C_RED,
    C_SPINE,
    finalize,
    footnotes,
    save_chart,
    set_theme,
    subplots,
)

set_theme()

START = date(2025, 2, 1)
END = date(2026, 12, 20)

# Weekly net approval, Trump's second term, % points; None where no dot shows.
POLLS = [
    2.5, -2.0, 5.7, 3.7, 2.0, 0.2, -4.6, 1.5, -3.5, -8.2, -10.2, -12.8, -9.7, -9.7, None, -7.5,
    -8.4, -4.2, -9.8, -12.8, -13.8, -11.2, -11.4, -14.2, -14.4, -14.9, -13.8, -11.8, -16.3, -14.5,
    -13.2, -13.1, -18.0, -16.6, -13.7, -17.0, -14.7, -17.2, -18.9, -17.9, -17.0, -16.1, -19.2,
    -19.0, -13.8, -12.8, -18.5, -16.2, -16.9, -14.4, -20.1, -18.1, -13.8, -19.3, -16.2, -18.2,
    -20.7, -14.3, -18.2, -17.8, -22.6, -16.8, -17.6, -15.5, -22.1, -22.2, -21.9, -20.5, -25.7,
    -25.5, -24.8, -16.7, -21.7, -20.4, -25.4, -22.1, -24.1, -28.1, -23.5, -29.3, -25.8, -21.2,
    -24.5, -25.3, -22.8, -27.1, -27.1, -25.4, -27.6, None, None, None, -31.2, -26.1, -30.4, -22.5,
]  # fmt: skip

# Smoothed averages sampled every ~4 weeks: (weeks since START, % points).
TRUMP_II = [
    (0, 3.2), (3.87, -0.15), (7.96, -3.79), (12.05, -6.95), (16.14, -9.50), (20.23, -11.57),
    (24.32, -13.26), (28.41, -14.54), (32.49, -15.50), (36.58, -16.20), (40.67, -16.61),
    (44.76, -16.82), (48.85, -17.09), (52.94, -17.55), (57.02, -18.25), (61.11, -19.26),
    (65.20, -20.53), (69.29, -21.84), (73.38, -23.09), (77.47, -24.22), (81.56, -25.18),
    (85.64, -26.05), (89.73, -26.80), (95.43, -27.75),
]  # fmt: skip
TRUMP_I = [
    (0, -3.60), (2.39, -4.88), (6.48, -6.80), (10.56, -8.32), (12.61, -9.14), (16.70, -11.62),
    (20.79, -12.97), (24.87, -13.72), (28.96, -13.57), (31.01, -13.11), (35.10, -14.51),
    (39.18, -15.57), (43.27, -15.11), (47.36, -13.36), (51.45, -11.52), (53.49, -11.09),
    (57.58, -11.67), (59.63, -11.86), (63.72, -11.09), (67.80, -9.96), (71.89, -9.53),
    (73.94, -9.60), (80.07, -9.33), (86.20, -9.89), (90.29, -9.49), (94.38, -8.87),
    (96.42, -8.78), (98.29, -9.10),
]  # fmt: skip
BIDEN = [
    (0, 14.05), (2.39, 13.19), (4.43, 12.16), (6.48, 10.98), (8.52, 10.25), (10.56, 10.54),
    (12.61, 11.14), (14.65, 11.24), (16.70, 10.37), (18.74, 8.90), (22.83, 6.21), (26.92, 2.09),
    (28.96, -0.63), (31.01, -3.41), (33.05, -5.45), (35.10, -6.37), (39.18, -6.95),
    (43.27, -8.90), (45.32, -9.89), (49.41, -10.37), (53.49, -9.16), (57.58, -7.24),
    (59.63, -6.92), (63.72, -7.26), (67.80, -8.53), (69.85, -10.21), (71.89, -12.90),
    (73.94, -15.16), (75.98, -15.86), (78.02, -14.70), (80.07, -12.37), (82.11, -10.39),
    (86.20, -8.27), (88.25, -8.08), (90.29, -8.32), (94.38, -7.26), (98.29, -4.85),
]  # fmt: skip

C_TINT = "#FDF0EC"  # disapproval half
C_SALMON = "#F0A08F"  # same hue as Trump II, faded: same man, earlier term


def week(n: float) -> date:
    """Date ``n`` weeks after the axis start."""
    return START + timedelta(weeks=n)


def smooth(samples: list[tuple[float, float]]) -> tuple[list[date], np.ndarray]:
    """Dense curve through sampled points of an already-smoothed line."""
    weeks, values = np.array(samples).T
    dense = np.linspace(weeks[0], weeks[-1], 300)
    return [week(w) for w in dense], CubicSpline(weeks, values)(dense)


fig, ax = subplots("daily", height=5.8)

ax.axhspan(-40, 0, color=C_TINT, linewidth=0, zorder=0)

polls = [(week(i), v) for i, v in enumerate(POLLS) if v is not None]
ax.scatter(*zip(*polls), s=26, color=C_RED, alpha=0.38, linewidths=0, zorder=3)

ax.plot(*smooth(BIDEN), color="#A6A6A6", linewidth=1.8, zorder=4)
ax.plot(*smooth(TRUMP_I), color=C_SALMON, linewidth=1.8, zorder=4)
ax.plot(
    *smooth(TRUMP_II), color=C_RED, linewidth=3.2, solid_capstyle="butt", zorder=5,
    path_effects=[patheffects.withStroke(linewidth=5.2, foreground="white")],
)  # fmt: skip
latest_week, latest = TRUMP_II[-1]
ax.scatter(
    [week(latest_week)], [latest], s=75, color=C_RED, edgecolors=C_SPINE, linewidths=1.1, zorder=7
)

# Precedents in italic, the subject in bold.
italic = {"family": "IBM Plex Sans", "style": "italic", "fontsize": 9.5}  # Condensed has no italic
ax.text(week(8), 13.4, "Biden", color=C_LABEL_MUTED, **italic)
ax.text(week(1.6), -17.9, "Trump I", color=C_RED, alpha=0.85, **italic)
ax.text(
    week(43.5), -35.1, f"Trump II\n{latest:.0f} % points*", color=C_RED, fontsize=10.5,
    fontweight="bold", linespacing=1.35, va="center",
)  # fmt: skip

leader = {"arrowstyle": "-", "color": C_SPINE, "linewidth": 0.9, "shrinkA": 0, "shrinkB": 0}
ax.annotate("", xy=(week(4.43), -5.92), xytext=(week(5.6), -15.3), zorder=6,
            arrowprops=leader | {"connectionstyle": "arc3,rad=-0.22"})  # fmt: skip
ax.scatter([week(4.43)], [-5.92], s=8, color=C_SPINE, zorder=7)
ax.annotate("", xy=(week(95.2), -28.6), xytext=(week(66), -36.5), zorder=6,
            arrowprops=leader | {"connectionstyle": "arc3,rad=0.28"})  # fmt: skip

for y, text, va in ((1.0, "Approve", "bottom"), (-1.1, "Disapprove", "top")):
    ax.text(1.0, y, text, transform=ax.get_yaxis_transform(), ha="right", va=va,
            fontsize=10, fontweight="bold", color=C_SPINE, zorder=8)  # fmt: skip

ax.set_xlim(START, date(2027, 1, 20))
ax.set_ylim(-40, 21)
ax.set_yticks([20, 10, 0, -10, -20, -30, -40])
ax.set_yticklabels(["20", "10", "0", "-10", "-20", "-30", "-40"])

# Months on short ticks, the year break on a long one, years centred on their span.
ax.set_xticks([date(2026, 1, 1)])
ax.xaxis.set_minor_locator(mdates.MonthLocator())
ax.tick_params(axis="x", which="major", length=9, width=0.9, color=C_SPINE, labelbottom=False)
ax.tick_params(axis="x", which="minor", length=4, width=0.8, color=C_SPINE)
for middle, text in ((date(2025, 7, 17), "2025"), (date(2026, 7, 1), "2026")):
    ax.annotate(text, (mdates.date2num(middle), 0), xycoords=("data", "axes fraction"),
                xytext=(0, -11), textcoords="offset points", ha="center", va="top",
                fontsize=9, color=C_SPINE)  # fmt: skip

finalize(
    ax,
    title="How is the president doing?",
    descriptor="Net approval rating, by presidential term, % points",
    autoscale_y=False,
)
footnotes(fig, "*Smoothed average at November 30th", source="Source: The Economist/YouGov")

save_chart(__file__)
