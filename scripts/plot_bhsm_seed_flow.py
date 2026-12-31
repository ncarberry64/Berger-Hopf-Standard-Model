"""Compare the initial preparations and the actual returning flow on one page."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"seed_flow.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"seed_flow.json").read_bytes())
    r = data["results"]
    cases = r["launch"]["cases"]
    example = cases[1]
    t = np.array(example["time"])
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

    label(.056, .94, "Can the returning flow hold a distorted loop?", 20, bold=True)
    label(.057, .89, "BHSM   /   Linear contact on a fixed optical sphere   /   The two launches start at rest with the same distortion.", 10.6, MUTED)
    label(.057, .819, "A    The longest distortion", 13, bold=True)
    label(.057, .774, "Displacement relative to its initial value, middle pressure setting", 10, MUTED)
    ax = axes([.102, .47, .646, .254])
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 2.55)
    ax.set_yticks(np.arange(6)/2)
    ax.set_xticks(np.arange(5))
    ax.axhline(1, color=MUTED, lw=1, ls=":")
    for key, name, color in (("free_first", "Uniform flow", ORANGE),
                             ("prepared_first", "Prepared flow", TEAL)):
        a = example[key]
        ax.plot(t, a, color=color, lw=2.7)
        ax.scatter(4, a[-1], s=39, color=color, clip_on=False)
        ax.text(4.09, a[-1], f"{name}  {a[-1]:.2f}×", color=color, weight="bold", va="center", fontsize=10)
    label(.774, .44, "Optical time →", 10, MUTED)
    label(.057, .365, "B    Shorter ripples", 12, bold=True)
    label(.527, .365, "C    How much alignment develops?", 12, bold=True)
    label(.057, .323, "Same uniform launch, middle pressure", 10, MUTED)
    label(.527, .323, "Fraction of the needed overlap at time 4", 10, MUTED)
    ax = axes([.102, .131, .321, .154])
    ax.set_xlim(0, 4)
    ax.set_xticks(np.arange(5))
    ax.set_ylim(-.2, 1.05)
    ax.set_yticks([0, .5, 1])
    ax.axhline(0, color=MUTED, lw=.8)
    ax.plot(t, example["cube"], color=BLUE, lw=2.4)
    ax.plot(t, example["mixed"], color=PURPLE, lw=2.4)
    label(.093, .069, "One angle", 10, BLUE, True)
    label(.223, .069, "Both angles", 10, PURPLE, True)
    ax = axes([.618, .118, .314, .18])
    ax.set_xlim(0, 1.)
    ax.set_ylim(2.5, -.5)
    ax.set_xticks([])
    ax.set_yticks([0, 1, 2], ["Low", "Middle", "High"])
    ax.grid(False)
    for j, row in enumerate(cases):
        share = row["supplied_fraction"][-1]
        ax.barh(j, 1, color="#E6ECEF", height=.55)
        ax.barh(j, share, color=BLUE, height=.55)
        ax.text(share+.022, j, f"{100*share:.1f}%", color=INK, fontsize=10, weight="bold", va="center")
    label(.537, .069, "Pressure", 9.7, MUTED)
    label(.833, .069, "100% needed", 9.7, MUTED)
    label(.056, .025, "The prepared flow is a calculated initial condition. The arriving rays must carry the correct direction and timing.", 9.7, MUTED)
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
