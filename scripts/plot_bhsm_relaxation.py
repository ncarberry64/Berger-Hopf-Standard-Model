"""Charge isolation and forward response under pressure."""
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
OUTPUT = ROOT/"artifacts/systems/relaxation.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    study = results["motion"]
    series = study["separated"]
    t = np.array(study["time_over_pi"])
    fig = plt.figure(figsize=(11.5, 8.2), facecolor="white")
    fig.text(.093, .934, "Pressure restores the width while the charges keep mixing",
             fontsize=18, color=INK, weight="bold")
    fig.text(.093, .885, "BHSM   /   Forward motion under the pressure inferred at launch   /   Two passages across the surface",
             fontsize=11, color="#496377")
    top, bottom = [fig.add_axes([.093, y, .84, .247]) for y in (.54, .166)]
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", length=0, pad=6, colors="#496377")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=.75)
        ax.set(xlim=(0, 2), xticks=[0, .5, 1, 1.5, 2])
    top.set_title("Largest net charge any moving region can enclose", loc="left", pad=13,
                  color=INK, weight="bold", fontsize=12)
    top.set(yticks=[0, .25, .5, .75, 1], ylim=(-.03, 1.04), xticklabels=[])
    top.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    top.plot(t, series["contrast"], color=TEAL, lw=2.35)
    top.plot(t[:33], study["together_contrast"], color=BROWN, lw=2.1)
    for j in (16, 48):
        top.scatter(t[j], series["contrast"][j], s=32, color=TEAL, zorder=3)
        top.text(t[j], .33, f'{series["contrast"][j]:.1%}', color=TEAL, ha="center", weight="bold")
    top.text(1., .755, "Started apart", color=TEAL, ha="center")
    top.text(.025, .1, "Started together    /    sampled peak 2.8%", color=BROWN)
    bottom.set_title("Change in width caused by the added disturbance", loc="left", pad=14,
                     color=INK, weight="bold", fontsize=12)
    bottom.set(ylim=(-1.14, 1.16), yticks=[-1, 0, 1],
               xticklabels=["0", "π/2", "π", "3π/2", "2π"])
    bottom.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    bottom.axhline(0, color="#7a92a2", lw=1)
    d = np.array(study["displacement_fraction"])
    bottom.plot(t, d, color=BLUE, lw=2.2)
    bottom.fill_between(t, 0, d, color=BLUE, alpha=.09)
    bottom.text(1., 1.10, "Relative to the initial push", transform=bottom.transAxes,
                ha="right", color="#496377")
    bottom.set_xlabel("Elapsed proper time divided by the reference radius", labelpad=8, color=INK)
    fig.text(.093, .034, "The lower curve subtracts a matching run without the extra push. Both runs move forward with the same surrounding pressure.",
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
