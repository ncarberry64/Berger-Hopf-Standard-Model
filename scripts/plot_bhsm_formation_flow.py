"""Compare the directional releases and contact constraint on one page."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"formation_flow.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"formation_flow.json").read_bytes())
    r = data["results"]
    result = r["selection"]
    s = result["sample"]
    t = np.array(s["time"])
    cross = result["first_clock_return"]
    time = cross["time"]
    axes_mean = r["readout"]["contact_source"]["cases"]["e"]["isolated_axis_mean"]
    fig = plt.figure(figsize=(11.4, 8.4), facecolor="white")

    def label(x, y, msg, size=10, color=INK, bold=False):
        fig.text(x, y, msg, va="center", fontsize=size, color=color, weight="bold" if bold else "normal")

    def axes(box):
        ax = fig.add_axes(box)
        ax.grid(axis="y", color=GRID, lw=.7)
        ax.set_axisbelow(True)
        for line in ax.spines.values():
            line.set_visible(False)
        ax.tick_params(length=0, labelsize=9, colors=MUTED, pad=5)
        return ax

    label(.057, .946, "Which paths push a distorted loop back?", 20, bold=True)
    label(.057, .897, "BHSM formation study    /    Pressure contribution for a fixed loop, per unit intensity and squared disturbance", 10.6, MUTED)
    label(.057, .831, "A    Two ways to share the initial disturbance", 13, bold=True)
    label(.056, .786, "Positive values oppose a distortion. Each point tests the distribution of paths at that instant on a stationary loop.", 10, MUTED)
    ax = axes([.105, .521, .833, .222])
    def series(a):
        a.axhline(0, color=INK, lw=1)
        a.axvline(time, color=MUTED, ls=":", lw=1.1)
        for name, color in [("cube", BLUE), ("hopf", TEAL)]:
            a.plot(t, s["aligned_shape"][name], lw=2.4, color=color)
            a.scatter(time, cross["aligned_shape"][name], color=color, s=39,
                      edgecolor="white", lw=1, zorder=4)
    series(ax)
    ax.set_xlim(0, t[-1])
    ax.set_ylim(-4, 25)
    ax.set_yticks([-3, 0, 6, 12, 18, 24])
    ax.text(time-.12, 18.8, "First return of\nthe clock ratio",
            color=MUTED, fontsize=9.5, ha="right")
    label(.092, .457, "Two pure directions", 10, BLUE, True)
    label(.315, .457, "Two pure and two mixed directions", 10, TEAL, True)
    label(.785, .457, "Optical time →", 10, MUTED)
    label(.057, .383, "B    At the first return", 12, bold=True)
    label(.512, .383, "C    Average over the two oscillations", 12, bold=True)
    ax = axes([.097, .139, .292, .196])
    series(ax)
    ax.set_xlim(3.64, 4.17)
    ax.set_ylim(-3.5, 3.5)
    ax.set_xticks([3.7, 3.9, 4.1])
    ax.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    for name, color, dy in [("cube", BLUE, -.84), ("hopf", TEAL, .54)]:
        value = cross["aligned_shape"][name]
        ax.text(time+.013, value+dy, f"{value:+.2f}", weight="bold", fontsize=10, color=color)
    bars = axes([.669, .126, .283, .21])
    bars.set_yticks([0, 1, 2, 3], ["Two directions", "Four directions", "All equally", "Saved contact*"])
    bars.set_ylim(3.5, -.5)
    bars.set_xlim(-2., 14.5)
    bars.grid(False)
    bars.set_xticks([])
    bars.axvline(0, color=INK, lw=.8)
    avg = result["mean_coefficients"]["aligned_shape"]
    for i, (value, color) in enumerate([(avg["cube"], BLUE), (avg["hopf"], TEAL),
                                         (0., MUTED), (axes_mean["mean_coefficients"], ORANGE)]):
        bars.barh(i, value, height=.45, color=color)
        bars.text(max(value, 0)+.25, i, f"{value:+.2f}" if value else "0",
                  va="center", weight="bold", fontsize=10, color=color)
    label(.057, .064, "*Only the two cubic projections of the saved contact, tested in isolation and averaged across both loop directions.", 9.6, MUTED)
    label(.057, .031, "The total force also depends on tension and the motion of the boundary.", 9.6, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=120, metadata={"Software": "BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    blob = render()
    if render() != blob:
        raise SystemExit("Inconsistent rendering")
    if args.write:
        OUT.write_bytes(blob)
    if blob != OUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUT.name)
