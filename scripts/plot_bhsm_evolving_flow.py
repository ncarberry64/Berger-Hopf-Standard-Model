"""Compare marker displacement with the evolving geometry and the retarded path response."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"evolving_flow.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"evolving_flow.json").read_bytes())
    r = data["results"]
    fig = plt.figure(figsize=(11.4, 7.3), facecolor="white")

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

    label(.054, .938, "What still moves when the charge nearly returns?", 20, bold=True)
    label(.054, .879, "BHSM    /    One circuit after a small phase change of the charged pair    /    Smooth boundary, scalar gravity", 10.5, MUTED)
    label(.054, .793, "Charge boundary", 13, BLUE, True)
    label(.54, .793, "Surrounding flow", 13, TEAL, True)
    label(.054, .744, "Change in the circumference at the charge zero", 10, MUTED)
    label(.54, .744, "Change in the density of the passing paths", 10, MUTED)
    phase = r["phase"]["refined"]
    x = np.array(phase["turns"])
    panels = [(axes([.105, .303, .348, .387]), BLUE, "circumference", .054),
              (axes([.588, .303, .348, .387]), TEAL, "sky_density", .54)]
    for ax, color, field, at in panels:
        arr = 100*np.array(phase["series"][field])/phase["peak"][field]
        ax.set_xlim(0., 1.02)
        ax.set_ylim(-3., 104.)
        ax.set_xticks([0., .25, .5, .75, 1.], ["0", "¼", "½", "¾", "1"])
        ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
        ax.set_xlabel("Optical circuits", color=MUTED, labelpad=7)
        ax.fill_between(x, 0., arr, color=color, alpha=.09)
        ax.plot(x, arr, color=color, lw=1.9)
        ax.scatter([1.], [arr[-1]], color=color, s=40, zorder=3)
        label(at, .173, f"At one circuit     {arr[-1]:.2f}% of peak", 12, color, True)
    label(.054, .094, "The two traces use separate scales. Each shows the magnitude relative to its own largest sample.", 10.4, INK, True)
    label(.054, .05, "The launch supplies no disturbance to the passing paths. Each percentage measures an amplitude.", 9.9, MUTED)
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
