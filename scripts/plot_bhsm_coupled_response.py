"""Compare first returns and the growing contribution to the angular response."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"coupled_response.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"coupled_response.json").read_bytes())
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

    row = r["scan"][-1]
    label(.054, .937, "A near return can hide a growing distortion", 20, bold=True)
    label(.054, .881, "BHSM    /    Charged pair, electromagnetic waves, parent shape and circulating paths    /    Linear response", 10.5, MUTED)
    label(.054, .799, "A    One circuit after release", 13, bold=True)
    label(.054, .752, "Amplitude remaining as a share of each sampled peak", 10, MUTED)
    points = [("circle", "Charge boundary", BLUE), ("magnetic_tor", "Magnetic flux  1", PURPLE),
              ("magnetic_pol", "Magnetic flux  2", PURPLE), ("electric_tor", "Electric field  1", PURPLE),
              ("electric_pol", "Electric field  2", PURPLE), ("shear_odd", "Shear  1", TEAL),
              ("shear_even", "Shear  2", TEAL), ("sky_density", "Passing flow", ORANGE)]
    left = axes([.197, .28, .267, .414])
    left.set_xscale("log")
    left.set_xlim(.095, 315.)
    left.set_ylim(-.47, 7.5)
    left.set_xticks([.1, 1, 10, 100], ["0.1%", "1%", "10%", "100%"])
    left.set_yticks(range(8), [val[1] for val in points[::-1]])
    left.grid(visible=False)
    left.grid(axis="x", color=GRID, lw=.8)
    for i, (key, _, color) in enumerate(points):
        end = 100*row["end"][key]/row["peak"][key]
        left.plot(end, 7-i, "o", color=color, ms=6)
        left.text(end*1.29, 7-i, f"{end:.2f}%", color=color, va="center", fontsize=9)
    label(.54, .799, "B    The part that grows", 13, bold=True)
    label(.54, .752, "Amplitude relative to its own starting value", 10, MUTED)
    right = axes([.587, .325, .354, .358])
    k = np.linspace(0., 300., 301)
    rate = row["leading"]["growth"]
    right.set_xlim(0., 300.)
    right.set_ylim(.75, 9.)
    right.set_yticks([1,2,4,6,8], ["1×","2×","4×","6×","8×"])
    right.set_xticks([0, 50, 100, 150, 200, 250, 300])
    right.set_xlabel("Optical circuits", color=MUTED, labelpad=8)
    for j, (rung, color) in enumerate(zip(r["scan"], [TEAL, ORANGE, BLUE], strict=True)):
        right.plot(k, np.exp(2*np.pi*k*rung["leading"]["growth"]), color=color, lw=3-j*.5)
    for k in np.arange(1,4)*np.log(2)/(2*np.pi*rate):
        height = np.exp(2*np.pi*k*rate)
        right.plot([k,k],[.75,height],":",lw=.8,color=MUTED)
        right.plot(k,height,"o",ms=5,color=BLUE)
    right.text(9,7.6,"Both angular directions", color=BLUE, fontsize=10, weight="bold")
    right.text(9,6.85,"Three resolutions overlap", color=MUTED, fontsize=9)
    label(.054, .163, "Most of the flow disturbance remains.", 10.5, INK, True)
    label(.54, .163, f"The leading part doubles every {np.log(2)/(2*np.pi*rate):.1f} circuits.", 10.5, INK, True)
    label(.054, .09, "The left panel uses a logarithmic scale. The numbers 1 and 2 identify the two polarizations.", 10, MUTED)
    label(.054, .047, "The right panel follows one initially tiny contribution. The total distortion also includes other oscillations.", 10, MUTED)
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
