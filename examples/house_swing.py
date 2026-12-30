# /// script
# requires-python = ">=3.12"
# dependencies = ["matplotlib", "numpy"]
# ///
"""Replica of *The Economist*'s "House swing from 2024".

A wind-map of an election: one triangle per county, leaning left and blue where
the margin moved towards the Democrats, right and red where it moved towards
the Republicans. Direction, hue and lean all say the same thing, so the swing
reads as weather long before any single county does. A bigger shift is longer
and leans further, both from a visible minimum, so even a one-point move shows
its direction. The base grows with the square root of the votes cast, so cities
carry weight and empty counties don't shout.

Real data: Associated Press counts of the 2026 House vote by county (updated
November 19th 2026, so fuller than the original's election-night snapshot)
against the 2024 presidential vote, compiled by Andy Cotgreave's County Swing
Machine, which embeds its data and state outlines in one page. Counties with no
Democrat-v-Republican House race are blank, as in the original; Connecticut,
which reports by planning region, is a single statewide triangle.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from matplotlib.collections import LineCollection, PolyCollection

from examples._data import load_csv_text
from graphs import C_RED, C_SPINE, PALETTE, finalize, save_chart, set_theme, subplots

set_theme()

DATA_URL = (
    "https://raw.githubusercontent.com/acotgreave/county-swing-map/"
    "9d407e3e7d611c6164c5a58a110fcc2fa5c2f13e/index.html"
)

# Encoding measured off the original, per % point of swing.
MIN_LENGTH, LENGTH_PER_POINT = 10, 0.65  # map units
MIN_LEAN, LEAN_PER_POINT, MAX_LEAN = 10, 2.2, 55  # degrees from vertical
MIN_BASE, BASE_PER_ROOT_VOTE, MAX_BASE = 2.0, 0.014, 12  # map units


def load_map() -> dict:
    """Return the page's embedded ``const DATA = {...}`` object."""
    page = load_csv_text(DATA_URL)
    marker = "const DATA = "
    start = page.index(marker) + len(marker)
    return json.JSONDecoder().raw_decode(page, start)[0]


def swings(data: dict) -> list[tuple[float, float, float, int]]:
    """Return (x, y, swing towards Democrats in % points, votes) per county."""
    before, after = data["votes"]["2024"], data["votes"]["2026"]
    places = data["counties"] | {f"S{k}": v for k, v in data["states"].items()}
    rows = []
    for fips, (dem, rep, votes, _counted, partly_contested, base) in after.items():
        if fips not in places or fips not in before:
            continue
        if partly_contested and base is None:
            continue
        old_dem, old_rep, old_votes = before[fips]
        # Where only part of a county had a contested race, ``base`` is the 2024
        # margin in that same part (stored x10,000).
        old_margin = base / 10_000 if partly_contested else (old_dem - old_rep) / old_votes
        x, y = places[fips][:2]
        rows.append((x, y, 100 * ((dem - rep) / votes - old_margin), votes))
    return rows


def triangle(x: float, y: float, swing: float, votes: int) -> np.ndarray:
    """Triangle standing on (x, y), leaning left for a Democratic swing."""
    size = abs(swing)
    lean = np.radians(min(MIN_LEAN + size * LEAN_PER_POINT, MAX_LEAN)) * (-1 if swing > 0 else 1)
    length = MIN_LENGTH + size * LENGTH_PER_POINT
    half_base = np.clip(np.sqrt(votes) * BASE_PER_ROOT_VOTE, MIN_BASE, MAX_BASE) / 2
    along = np.array([np.sin(lean), -np.cos(lean)])  # y grows downwards
    across = np.array([-along[1], along[0]])
    foot = np.array([x, y])
    return np.array([foot - across * half_base, foot + across * half_base, foot + along * length])


def state_borders(topology: dict) -> list[np.ndarray]:
    """Decode the TopoJSON arcs that the state outlines use."""

    def arc_ids(node: list | int) -> set[int]:
        if isinstance(node, int):
            return {node if node >= 0 else ~node}
        return set().union(*map(arc_ids, node))

    used = set().union(*(arc_ids(g["arcs"]) for g in topology["objects"]["states"]["geometries"]))
    scale, offset = topology["transform"]["scale"], topology["transform"]["translate"]
    return [np.cumsum(topology["arcs"][i], axis=0) * scale + offset for i in sorted(used)]


data = load_map()
counties = swings(data)

fig, ax = subplots("daily", height=4.0)

ax.add_collection(
    LineCollection(state_borders(data["statesTopo"]), colors=C_SPINE, linewidths=0.45, zorder=2)
)
for color, towards_democrats in ((PALETTE["blue"], True), (C_RED, False)):
    shapes = [triangle(*c) for c in counties if (c[2] > 0) is towards_democrats]
    ax.add_collection(
        PolyCollection(shapes, facecolors=color, linewidths=0, zorder=3 if towards_democrats else 4)
    )

# Key: two example triangles that double as the direction cue.
for x, swing, color, text in (
    (620, 45, PALETTE["blue"], "More Dem"),
    (638, -45, C_RED, "More Rep"),
):
    ax.add_collection(
        PolyCollection([triangle(x, 584, swing, 600_000)], facecolors=color, linewidths=0, zorder=5)
    )
    ax.text(x, 594, text, color=color, fontsize=10, ha="right" if swing > 0 else "left", va="top")

ax.set_xlim(-62, 962)
ax.set_ylim(628, 4)
ax.set_xticks([])
ax.set_yticks([])
ax.set_aspect("equal")
ax.set_axis_off()

finalize(
    ax,
    title="House swing from 2024",
    descriptor="Change in vote margin from Trump/Harris 2024, by county",
    source="Source: Associated Press, counts to November 19th 2026, "
    "via [County Swing Machine](https://swing.howtospeakdata.com)",
    y_axis_right=False,
    autoscale_y=False,
    zero_rule=False,
    y_labels="ticks",
)

save_chart(__file__)
