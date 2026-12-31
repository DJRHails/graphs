"""highlight_band, baseline_labels and blank ticks all end flush with the y-label column."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.colors import to_rgba

from graphs import (
    C_SPINE,
    baseline_labels,
    finalize,
    halo,
    highlight_band,
    italic_text,
    leader_line,
    scatter_highlight,
    set_theme,
    subplots,
)


@pytest.fixture
def ax():
    set_theme()
    fig, ax = subplots("daily")
    ax.plot([0, 1, 2], [15, -5, -28])
    ax.set_ylim(-40, 20)
    ax.set_yticks([20, 0, -20, -40])
    yield ax
    plt.close(fig)


def _finish(ax, **kwargs) -> None:
    finalize(ax, title="t", descriptor="d", autoscale_y=False, **kwargs)
    ax.figure.canvas.draw()


def _stub_at(ax, y: float):
    """The gutter extension of the gridline at ``y``."""
    return next(
        line
        for line in ax.lines
        if line.get_gid() == "y-labels-on-grid" and line.get_ydata()[0] == y
    )


def _frozen_labels(ax) -> list[str]:
    return [t.get_text() for t in ax.texts if t.get_gid() == "y-labels-on-grid"]


@pytest.mark.parametrize("right", [True, False])
def test_band_ends_flush_with_the_gridlines(ax, right):
    band = highlight_band(ax, -40, 0)
    _finish(ax, y_axis_right=right)
    near, edge = _stub_at(ax, -20).get_xdata()
    assert abs(edge - near) > 0.01
    span = (band.get_x(), band.get_x() + band.get_width())
    assert span == pytest.approx((0, edge) if right else (edge, 1))
    # What is painted, after clipping, covers the gutter too.
    painted = band.get_tightbbox(ax.figure.canvas.get_renderer())
    assert painted.width == pytest.approx(ax.bbox.width * (span[1] - span[0]))


def test_band_stays_inside_the_y_limits(ax):
    band = highlight_band(ax, -500, 0)
    ax.set_ylim(-40, 20)
    _finish(ax)
    painted = band.get_tightbbox(ax.figure.canvas.get_renderer())
    assert painted.y0 == pytest.approx(ax.bbox.y0)


def test_baseline_labels_replace_the_number_and_keep_its_rule(ax):
    baseline_labels(ax, "Approve", "Disapprove")
    _finish(ax)
    assert "0" not in _frozen_labels(ax)
    assert "20" in _frozen_labels(ax)
    rule = _stub_at(ax, 0)
    assert to_rgba(rule.get_color()) == to_rgba(C_SPINE)
    renderer = ax.figure.canvas.get_renderer()
    edge_px = ax.transAxes.transform((rule.get_xdata()[1], 0))[0]
    names = {t.get_text(): t.get_window_extent(renderer) for t in ax.texts}
    zero_px = ax.transData.transform((0, 0))[1]
    assert names["Approve"].x1 == pytest.approx(edge_px, abs=1.5)
    assert names["Disapprove"].x1 == pytest.approx(edge_px, abs=1.5)
    assert names["Disapprove"].y1 < zero_px < names["Approve"].y0


def test_baseline_labels_follow_a_left_column_and_a_nonzero_baseline(ax):
    baseline_labels(ax, "Above target", "Below target", y=-20)
    _finish(ax, y_axis_right=False)
    frozen = _frozen_labels(ax)
    assert "0" in frozen
    assert len(frozen) == 3  # 20, 0 and -40: only the baseline's own number goes
    renderer = ax.figure.canvas.get_renderer()
    edge_px = ax.transAxes.transform((_stub_at(ax, -20).get_xdata()[1], 0))[0]
    names = {t.get_text(): t.get_window_extent(renderer) for t in ax.texts}
    assert names["Above target"].x0 == pytest.approx(edge_px, abs=1.5)
    assert names["Below target"].x0 == pytest.approx(edge_px, abs=1.5)


def test_blank_tick_keeps_its_gridline_extension(ax):
    ax.set_yticklabels(["20", "0", "", "-40"])
    _finish(ax)
    assert _stub_at(ax, -20).get_xdata()[1] == _stub_at(ax, 20).get_xdata()[1]


def test_italic_text_resolves_to_an_italic_face():
    set_theme()
    path = fm.findfont(fm.FontProperties(**italic_text()))
    assert fm.get_font(path).style_name.lower().endswith(("italic", "oblique"))


def test_leader_line_runs_from_label_to_mark(ax):
    leader = leader_line(ax, (0.5, 10), (1, -5), dot=True)
    assert leader.xyann == (0.5, 10)
    assert leader.xy == (1, -5)
    assert ax.collections[-1].get_offsets().tolist() == [[1, -5]]


def test_ringed_highlight_is_outlined_and_sits_over_the_lines(ax):
    dots = scatter_highlight(ax, [1, 2], [-5, -28], size=[40, 90], ringed=True)
    assert to_rgba(dots.get_edgecolor()[0]) == to_rgba(C_SPINE)
    assert dots.get_zorder() > max(line.get_zorder() for line in ax.lines)


def test_halo_shows_either_side_of_a_line_of_any_width():
    fig = plt.figure(figsize=(1, 1), dpi=72, facecolor="blue")
    fig.add_artist(
        plt.Line2D([0, 1], [0.5, 0.5], color="red", linewidth=10, path_effects=halo(10, extra=8))
    )
    fig.canvas.draw()
    column = np.asarray(fig.canvas.buffer_rgba())[:, 36, :3]
    plt.close(fig)
    assert (column == 255).all(axis=1).sum() == pytest.approx(8, abs=2)
