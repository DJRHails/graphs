# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib"]
# ///
"""Replica of *The Economist*'s "Military deaths as % of country population".

A bubble scatter with three quantitative channels: the year a country left a
war (x), its military deaths as a share of population on a log axis (y), and
the absolute toll as bubble *area*. The log axis is what lets Paraguay's 40%
and the Boxer Rebellion's 0.0005% share a panel. History is one faded hue;
five labelled belligerents get outlines; only today's war gets solid colour,
with its two sides told apart by hue.

Real data. ``data/war_deaths.csv`` holds battle deaths from the Correlates of
War Inter-State War Data v4.0 joined to each state's population in the year it
entered the war (National Material Capabilities v6.0). Following the original,
only belligerents with at least 1,000 deaths are kept, repeat entries within
one war are summed, and the second Sino-Japanese war is folded into the second
world war. Correlates of War stops in 2003, so the later wars in ``RECENT``
are read off the published chart.
"""

import csv
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphs import (
    C_LABEL_MUTED,
    C_RED,
    C_SPINE,
    PALETTE,
    finalize,
    footnotes,
    save_chart,
    set_theme,
    subplots,
    x_axis_label,
    y_axis_label,
)

set_theme()


class Belligerent(NamedTuple):
    """One country's part in one war."""

    war: str
    country: str
    end_year: int
    deaths: int
    share: float  # military deaths as % of population


DATA = Path(__file__).resolve().parent / "data" / "war_deaths.csv"
with DATA.open(encoding="utf-8") as f:
    history = [
        Belligerent(
            r["war"],
            r["country"],
            int(r["end_year"]),
            int(r["military_deaths"]),
            100 * int(r["military_deaths"]) / int(r["population"]),
        )
        for r in csv.DictReader(f)
    ]

# Russia and Ukraine sit at the midpoints of the published ranges. The original
# leaves the smallest 2026 bubble unlabelled; its size and share fit North Korea.
RUSSIA = Belligerent("Russia-Ukraine war", "Russia", 2026, 788_000, 0.53)
UKRAINE = Belligerent("Russia-Ukraine war", "Ukraine", 2026, 170_000, 0.385)
RECENT = [
    Belligerent("Nagorno-Karabakh war", "Armenia", 2020, 3_600, 0.130),
    Belligerent("Nagorno-Karabakh war", "Azerbaijan", 2020, 2_800, 0.029),
    Belligerent("Russia-Ukraine war", "North Korea", 2026, 2_100, 0.0088),
    RUSSIA,
    UKRAINE,
]
everyone = history + RECENT
war_count = len({b.war for b in everyone})

OUTLINED = [
    ("Second world war", "USSR"),
    ("First world war", "Germany"),
    ("First world war", "Russia"),
    ("Iran-Iraq", "Iraq"),
    ("Iran-Iraq", "Iran"),
]

C_FADED = "#F2A396"
AREA_PER_MILLION = 330.0  # points² of marker per 1m deaths: area, not radius, scales


def area(deaths: float) -> float:
    """Marker area (points²) for a death toll."""
    return AREA_PER_MILLION * deaths / 1e6


fig, ax = subplots("daily", height=6.6)

# Largest first, white-edged, so small bubbles stay legible inside big ones.
backdrop = [
    b for b in everyone if (b.war, b.country) not in OUTLINED and b not in (RUSSIA, UKRAINE)
]
for b in sorted(backdrop, key=lambda b: -b.deaths):
    ax.scatter(
        b.end_year, b.share, s=area(b.deaths), color=C_FADED, alpha=0.75,
        edgecolors="white", linewidths=0.5 if b.deaths > 8_000 else 0, zorder=3,
    )  # fmt: skip
for b in history:
    if (b.war, b.country) in OUTLINED:
        ax.scatter(
            b.end_year, b.share, s=area(b.deaths), color=C_RED, alpha=0.18, linewidths=0, zorder=4
        )
        ax.scatter(
            b.end_year,
            b.share,
            s=area(b.deaths),
            facecolors="none",
            edgecolors=C_RED,
            linewidths=1.2,
            zorder=5,
        )
for b, color in ((RUSSIA, C_RED), (UKRAINE, PALETTE["blue"])):
    ax.scatter(
        b.end_year,
        b.share,
        s=area(b.deaths),
        color=color,
        edgecolors=C_SPINE,
        linewidths=1.0,
        zorder=6,
    )


def label(x: float, y: float, rows: list[tuple[str, str]]) -> None:
    """Stacked label from (text, weight) rows, masking the gridlines behind it."""
    for i, (text, weight) in enumerate(rows):
        ax.annotate(
            text, (x, y), xytext=(0, -11.5 * i), textcoords="offset points",
            fontsize=8.5, fontweight=weight, color=C_SPINE, va="center", zorder=8,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8, "alpha": 0.85},
        )  # fmt: skip


def leader(start: tuple[float, float], end: tuple[float, float], bend: float) -> None:
    """Thin curved rule from a label to its bubble."""
    ax.annotate(
        "", xy=end, xytext=start, zorder=7,
        arrowprops={"arrowstyle": "-", "color": C_SPINE, "linewidth": 0.9,
                    "connectionstyle": f"arc3,rad={bend}", "shrinkA": 0, "shrinkB": 0},
    )  # fmt: skip


toll = {(b.war, b.country): b for b in history}


def fact(war: str, country: str) -> str:
    """Return e.g. ``"1.8m dead, 2.6%"``, computed from the data."""
    b = toll[war, country]
    size = f"{b.deaths / 1e6:.1f}m" if b.deaths >= 1e6 else f"{b.deaths / 1e3:.0f}k"
    return f"{size} dead, {b.share:.1f}%"


label(
    1919,
    46,
    [
        ("Second world war", "bold"),
        ("Soviet Union", "medium"),
        (fact("Second world war", "USSR"), "normal"),
    ],
)
label(1838, 17, [
    ("First world war", "bold"),
    ("Germany", "medium"), (fact("First world war", "Germany"), "normal"),
    ("Russia", "medium"), (fact("First world war", "Russia"), "normal"),
])  # fmt: skip
label(1996.5, 11.5, [
    ("Iran-Iraq war", "bold"),
    ("Iraq", "medium"), (fact("Iran-Iraq", "Iraq"), "normal"),
    ("Iran", "medium"), (fact("Iran-Iraq", "Iran"), "normal"),
])  # fmt: skip
leader((1893, 5.2), (1907.5, 2.62), 0.3)
leader((1889, 1.45), (1906.8, 0.86), 0.3)

label(1914, 0.0062, [("Russia-Ukraine war†", "bold")])
for row, (b, color, text) in enumerate(
    [
        (RUSSIA, C_RED, "612-964k dead, 0.4-0.7%"),
        (UKRAINE, PALETTE["blue"], "116-224k dead, 0.3-0.5%"),
    ],
    start=1,
):
    name = ax.annotate(
        b.country, (1914, 0.0062), xytext=(0, -12.5 * row), textcoords="offset points",
        fontsize=8.5, fontweight="bold", color=color, va="center", zorder=8,
    )  # fmt: skip
    ax.annotate(
        text, (1, 0.5), xycoords=name, xytext=(3, 0), textcoords="offset points",
        fontsize=8.5, color=C_SPINE, va="center", zorder=8,
    )  # fmt: skip
leader((1992, 0.0068), (2028, 0.33), 0.42)

# Size key: open circles drawn at the same area scale as the data.
ax.text(
    1822,
    0.00105,
    "Number of\nmilitary deaths",
    fontsize=8.5,
    fontweight="medium",
    color=C_SPINE,
    va="center",
)
for x, deaths, text in ((1834, 3e6, "3m"), (1863, 1e6, "1m"), (1882, 1e5, "")):
    ax.scatter(
        x,
        0.00024,
        s=area(deaths),
        facecolors="none",
        edgecolors=C_LABEL_MUTED,
        linewidths=1.0,
        zorder=5,
    )
    ax.text(x, 0.00024, text, fontsize=8.5, color=C_SPINE, ha="center", va="center")
ax.text(1886, 0.00024, "100k", fontsize=8.5, color=C_SPINE, va="center")

ax.set_yscale("log")
ax.set_ylim(0.0001, 70)
ax.set_xlim(1819, 2046)
ax.set_yticks([40, 10, 1, 0.1, 0.01, 0.001, 0.0001])
ax.set_yticklabels(["40", "10", "1", "0.1", "0.01", "0.001", "0.0001"])
ax.minorticks_off()
ax.set_xticks([1829, 1850, 1875, 1900, 1925, 1950, 1975, 2000, 2026])
ax.set_xticklabels(["1829", "50", "75", "1900", "25", "50", "75", "2000", "26"])
x_axis_label(ax, "Final year country fought in war")
y_axis_label(ax, "Log scale")

finalize(
    ax,
    title="Military deaths as % of country population",
    descriptor=f"{len(everyone)} countries across {war_count} interstate wars*",
    autoscale_y=False,
)
footnotes(
    fig,
    "*With at least 1,000 military deaths. For China and Japan, the second "
    "Sino-Japanese war and the second world war are counted as one",
    "†Still at war; shown at 2026 using December estimates",
    source="Sources: [Correlates of War](https://correlatesofwar.org/); The Economist",
)

save_chart(__file__)
