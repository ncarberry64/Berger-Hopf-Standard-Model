"""Compare motion and phase drift in the path transport calculation."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"timing.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"timing.json").read_bytes())["results"]
    fine = data["repeated"][-1]
    fig = plt.figure(figsize=(11.5, 6.1), facecolor="white")
    def label(x, y, txt, size=11, color=INK, weight="normal"):
        fig.text(x, y, txt, fontsize=size, color=color, weight=weight)
    label(.055, .92, "The flow and charge drift apart in timing", 20, weight="bold")
    label(.056, .853, "BHSM   /   Both angular directions   /   Repeated path transport on the smooth parent", 11, MUTED)
    label(.056, .76, "A    Growth slows in both signals", 13, weight="bold")
    label(.54, .76, "B    Their frequencies shift in opposite directions", 12, weight="bold")
    label(.056, .709, "Rate relative to the initial growing motion", 10, MUTED)
    label(.54, .709, "Change per optical time, in millionths", 10, MUTED)
    a, b = fig.add_axes([.116, .30, .327, .355]), fig.add_axes([.60, .30, .327, .355])
    amp = np.linspace(0., .01, 161)
    g = np.array(fine["rate_in_measured_power"])
    for ax in [a, b]:
        ax.spines[:].set_visible(False)
        ax.tick_params(labelsize=9, colors=MUTED, length=0, pad=6)
        ax.set_xlim(0, .0102)
        ax.set_xticks([0, .0025, .005, .0075, .01], ["0", "0.0025", "0.005", "0.0075", "0.010"])
        ax.grid(axis="y", color=GRID, linewidth=.8)
        ax.set_xlabel("Charged amplitude per axis", fontsize=10, labelpad=9, color=MUTED)
    a.set_ylim(.46, 1.06)
    a.set_yticks(np.arange(5, 11)*.1, [str(x*10)+"%" for x in range(5, 11)])
    b.set_ylim(-35, 172)
    b.set_yticks([-25, 0, 50, 100, 150])
    for index, color, name in [(0, BLUE, "Charge"), (2, ORANGE, "Flow")]:
        pol = (amp[:, None]**(2*np.arange(len(g))))@g[:, index]
        for ax, value, fmt in ((a, pol[:, 0], "{:.1%}"), (b, -pol[:, 1]*data["frequency"][1]*1.e6, "{:+.1f}")):
            ax.plot(amp, value, color=color, lw=2.25)
            ax.plot(amp[-1], value[-1], "o", color=color, ms=5)
            ax.annotate(fmt.format(value[-1]), (amp[-1], value[-1]), xytext=(6, -3),
                        textcoords="offset points", fontsize=9.5, weight="bold", color=color)
        label(.06 if index == 0 else .27, .153, name if index == 0 else "Passing flow", 11, color, "bold")
    label(.06, .095, "Both growth rates remain positive. The chart shows a small-amplitude expansion through ninth order.", 10, MUTED)
    label(.06, .047, "This comparison lets the original shape respond. Additional changes in the average and angular shape remain open.", 10, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=128, metadata={"Software": "BHSM"})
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
