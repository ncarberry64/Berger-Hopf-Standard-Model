"""Show the magnetic reversals, parent work and evolution of disturbances."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"grounding.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"grounding.json").read_bytes())
    r = data["results"]["cycle"]
    cases, rec = r["cases"], r["record"]
    t = np.array(rec["phase"])
    fig = plt.figure(figsize=(11.4, 8.3), facecolor="white")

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

    label(.05, .95, "Magnetic reversals occur during both outflow and return", 19, bold=True)
    label(.05, .905, "BHSM    /    Trip 1431 to 1432    /    The dotted lines mark four reversals on the central surface.", 10.6, MUTED)
    label(.05, .837, "A    Central magnetic field", 12.5, bold=True)
    label(.05, .796, "Signed amplitude, scaled by 1,000", 9.7, MUTED)
    label(.52, .837, "B    Energy transferred since departure", 12.5, bold=True)
    label(.52, .796, "Optical energy, scaled by 1,000", 9.7, MUTED)
    a, b = axes([.083, .522, .38, .24]), axes([.55, .522, .39, .24])
    for ax in (a, b):
        ax.axhline(0., lw=1., color=MUTED)
        for turn in cases["e"]["events"]["central"]["fraction"]:
            ax.axvline(turn, lw=1., color=MUTED, ls=(0, (2, 3)))
        ax.set_xlim(0., 1.)
        ax.set_xticks(np.arange(5)/4, ["Start", "¼", "½", "¾", "End"])
    a.plot(t, 1000*np.array(rec["central"]), lw=2, color=PURPLE)
    b.plot(t, 1000*np.array(rec["gross"]), lw=1.8, color=BLUE)
    b.plot(t, 1000*np.array(rec["retained"]), lw=1.8, color=ORANGE)
    label(.05, .445, "Power at each reversal", 10, INK, True)
    label(.237, .445, "Out   /   Back   /   Out   /   Back", 10, PURPLE)
    label(.52, .445, "Charged energy given up", 10, BLUE, True)
    label(.756, .445, "Parent gain after losses", 10, ORANGE, True)
    label(.05, .373, "C    Do the disturbed states return toward the original?", 13, bold=True)
    label(.05, .333, "Change in electromagnetic difference energy over the trip. Each pair started with opposite turns.", 10.3, MUTED)
    ax = axes([.317, .105, .615, .203])
    ax.grid(False)
    ax.axvline(0., lw=1, color=INK)
    ax.set_xticks([])
    ax.set_yticks(range(4), ["Full acceleration    −", "Full acceleration    +", "Returning rays    −", "Returning rays    +"])
    ax.set_xlim(-1.23, 1.23)
    ax.set_ylim(3.5, -.5)
    for j, key in enumerate(["total_minus", "total_plus", "ray_minus", "ray_plus"]):
        diff = cases[key]["difference"]["components"]
        d = 100*(diff["all_fields"]["ratio"]-1)
        color = TEAL if d < 0 else ORANGE
        ax.barh(j, d, color=color, height=.56)
        ax.text(d+.035*np.sign(d), j, f"{d:+.2f}%", color=color, va="center",
                ha="right" if d < 0 else "left", fontsize=10, weight="bold")
    label(.05, .05, "A smaller field difference for one trip does not establish stable encapsulation. All five histories retain the same forces.", 9.8, MUTED)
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
