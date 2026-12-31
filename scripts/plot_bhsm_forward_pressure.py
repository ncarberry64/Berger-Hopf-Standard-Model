"""Compare the pressure and spectral responses on one page."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"forward_pressure.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"forward_pressure.json").read_bytes())
    r = data["results"]
    c = r["tube"]["controls"]["central"]
    modes = r["spectra"]["spectrum"]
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

    label(.052, .947, "How geometry changes the effect of pressure", 20, bold=True)
    label(.052, .897, "BHSM optical comparisons    /    Response to a small change in shape or local clock rate", 11, MUTED)
    label(.052, .825, "A    Same pressure, opposite forces on a distorted loop", 13, bold=True)
    label(.052, .782, "All three skies have the same initial energy, momentum and pressure. Only the distribution of directions changes.", 10, MUTED)
    ax = axes([.235, .557, .685, .183])
    ax.grid(False)
    ax.axvline(0, color=INK, lw=1)
    for i, key in enumerate(("plus", "aligned", "minus")):
        k = c[key][2]
        color = TEAL if k > 0 else ORANGE
        ax.barh(i, k, height=.46, color=color)
        ax.text(k+np.sign(k)*2, i, f"{k:+.2f}", va="center", color=color, weight="bold",
                ha="left" if k > 0 else "right", fontsize=10)
    ax.set_yticks([0, 1, 2], ["More fourth harmonic", "Archived distribution", "Less fourth harmonic"])
    ax.set_xlim(-123, 123)
    ax.set_xticks([])
    label(.249, .534, "Reinforces the distortion", 10, ORANGE, True)
    label(.728, .534, "Opposes the distortion", 10, TEAL, True)
    label(.052, .477, "Bars show the pressure contribution to first-mode stiffness in optical units. Surface tension contributes separately.", 10, MUTED)
    label(.052, .404, "B    Three readings of a common fold", 12, bold=True)
    label(.552, .404, "C    How much can free flow supply?", 12, bold=True)
    label(.052, .365, "Responses relative to their own degree 3 value", 10, MUTED)
    label(.552, .365, "Share of the required density change in the gravity test", 10, MUTED)
    left = axes([.088, .16, .366, .17])
    right = axes([.593, .16, .353, .17])
    ell = [k["ell"] for k in modes]
    for i, (key, color, mark) in enumerate((("current_rms", BLUE, "o"), ("magnetic_rate_rms", TEAL, "s"),
                                             ("charge_rate_rms", PURPLE, "^"))):
        y = np.array([k[key] for k in modes])
        left.plot(ell, y/y[0], color=color, marker=mark, ms=5, lw=2)
    left.set_ylim(.93, 1.51)
    left.set_yticks([1., 1.2, 1.4], ["1.0×", "1.2×", "1.4×"])
    left.set_xticks(ell)
    label(.08, .097, "Current", 9.5, BLUE, True)
    label(.177, .097, "Magnetic rate", 9.5, TEAL, True)
    label(.314, .097, "Charge rate", 9.5, PURPLE, True)
    ratios = [k["free_fraction"] for k in modes]
    right.bar(ell, ratios, color=BLUE, width=1.18)
    right.set_xticks(ell)
    right.set_ylim(0, .47)
    right.set_yticks([0., .2, .4])
    right.yaxis.set_major_formatter(PercentFormatter(1., decimals=0))
    for x, y in zip(ell, ratios):
        right.text(x, y+.012, f"{100*y:.1f}%", fontsize=8.8, ha="center", color=INK)
    label(.578, .097, "The directional stress is also missing.", 9.5, MUTED, True)
    label(.052, .037, "Both lower axes show spatial degree. Higher degrees vary over shorter distances. The gravity test uses a separate static background.", 9.4, MUTED)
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
