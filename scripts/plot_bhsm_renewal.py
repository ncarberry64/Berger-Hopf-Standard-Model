"""Show formation in an open strip and the direction test in the finite parent."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/renewal.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    study = data["results"]
    front = study["routes"]["formation"]
    trial = study["launch"]["larger_energy_power_two"]
    fig = plt.figure(figsize=(11, 6.5), facecolor="white")
    fig.text(.085, .912, "How the pattern forms and where recovery fails",
             fontsize=19, color=INK, weight="bold")
    fig.text(.085, .851, "BHSM   /   Two separate tests of the spacetime differential around a fixed seed",
             fontsize=11, color="#496377")
    left, right = [fig.add_axes([x, .25, .365, .45]) for x in (.085, .565)]
    for ax in (left, right):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="both", length=0, pad=6, colors="#496377")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=.85)
    left.set_title("Open paths around the seed", loc="left", pad=28, color=INK,
                   weight="bold", fontsize=13)
    left.text(0, 1.04, "Fraction of the final field pattern at the cuts",
              transform=left.transAxes, color="#496377")
    left.plot(front["time"], front["trace_fraction"], color=TEAL, lw=2.4, marker="o", ms=6)
    left.set(xlim=(-10, 10), ylim=(-.04, 1.06), xticks=[-8, -4, 0, 4, 8])
    left.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    left.set_xlabel("Time relative to the incoming front", labelpad=10, color=INK)
    left.text(-8, .54, f'{front["trace_fraction"][3]:.1%} at time 0', color=TEAL, weight="bold", fontsize=10)
    left.text(4.1, .77, f'{front["trace_fraction"][5]:.1%} by +8', color=TEAL, weight="bold", fontsize=10)
    right.set_title("Inside the finite parent", loc="left", pad=28, color=INK,
                    weight="bold", fontsize=13)
    right.text(0, 1.04, "Initial direction, each curve scaled to its own peak",
               transform=right.transAxes, color="#496377")
    x = np.array(trial["depth"])*2/np.pi
    right.axhline(0, color=INK, lw=.9)
    right.axvline(.25, color="#79909b", lw=1., ls="--")
    for key, color in [("required", BLUE), ("available", BROWN)]:
        y = np.array(trial[key])
        y /= np.max(np.abs(y))
        right.plot(x, y, color=color, lw=2.5)
        right.scatter(.25, np.interp(.25, x, y), s=40, color=color, zorder=10, edgecolor="white")
    right.text(.43, .72, "Pressure drives", color=BROWN, weight="bold", fontsize=10)
    right.text(.43, -.46, "Balance requires", color=BLUE, weight="bold", fontsize=10)
    right.set(xlim=(0, 1), xticks=[0, .25, .5, .75, 1], xticklabels=["Middle", "Cut", "½", "¾", "Tip"],
              ylim=(-1.11, 1.11), yticks=[-1, 0, 1], yticklabels=["−", "0", "+"])
    right.set_xlabel("Depth along the surrounding pattern", labelpad=10, color=INK)
    fig.text(.085, .077, "The open paths can carry energy away. The finite parent has to receive it and respond.",
             fontsize=10, color="#496377")
    fig.text(.085, .039, "The right panel uses the larger disturbance with the broadest correction. The signs at the cut oppose each other.",
             fontsize=10, color="#496377")
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, metadata={"Software": "BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    raw = render()
    if render() != raw:
        raise SystemExit("Rendering changed between passes")
    if args.write:
        OUTPUT.write_bytes(raw)
    if raw != OUTPUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUTPUT.name, matplotlib.__version__)
