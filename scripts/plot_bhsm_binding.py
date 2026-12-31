"""Supported charge isolation and pressure redistribution."""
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
OUTPUT = ROOT/"artifacts/systems/binding.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    contact, feedback, cuts = [results[s] for s in ("contact", "feedback", "cuts")]
    p = contact["history"]
    fig = plt.figure(figsize=(11., 7.9), facecolor="white")
    fig.text(.087, .928, "Which paths can keep charge separated?", fontsize=20, color=INK,
             weight="bold")
    fig.text(.087, .88, "BHSM   /   Prescribed geometry and current   /   One forward pressure cycle",
             fontsize=11, color="#496377")
    top = fig.add_axes([.30, .609, .60, .175])
    top.spines[:].set_visible(False)
    top.set_axisbelow(True)
    top.grid(axis="x", color=GRID, lw=.75)
    top.tick_params(length=0, pad=9, colors="#496377", labelsize=10)
    top.set(xlim=(0, 1), ylim=(-.5, 2.5), yticks=[2, 1, 0],
            yticklabels=["Round cap", "One tube", "Between linked tubes"])
    top.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    top.set_title("Charge inside the boundary at launch", color=INK, loc="left",
                  fontsize=12, pad=14, weight="bold")
    for y, val, kind, col in [(2, cuts["cap"]["jensen_ceiling"], "upper limit", BLUE),
                              (1, cuts["tube"]["jensen_ceiling"], "upper limit", BLUE),
                              (0, p[0]["enclosed"], "example", TEAL)]:
        top.barh(y, val, height=.57, color=col, alpha=.12)
        top.plot([val, val], [y-.27, y+.27], lw=3, color=col)
        top.text(val-.018, y, f"{val:.2%}   {kind}", color=col, fontsize=10,
                 va="center", ha="right", weight="bold")
    left = fig.add_axes([.087, .175, .375, .261])
    right = fig.add_axes([.574, .175, .347, .261])
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#496377", labelsize=10)
        ax.grid(axis="y", color=GRID, lw=.75)
        ax.set(xlim=(0, 2), xticks=[0, .5, 1, 1.5, 2], xticklabels=["0", "π/2", "π", "3π/2", "2π"])
        ax.set_xlabel("Forward optical time", labelpad=9, color="#496377")
    left.set_title("Outer field pressure", loc="left", color=INK, fontsize=12, pad=18, weight="bold")
    left.set(ylim=(78, 92), yticks=[80, 85, 90])
    left.plot([r["time_over_pi"] for r in p], [r["normal_stress_outer"] for r in p], color=BROWN, lw=2.7)
    left.text(0, .92, "Reference field, model units", color=BROWN, transform=left.transAxes)
    right.set_title("Charge between linked tubes", loc="left", color=INK, fontsize=12, pad=18,
                    weight="bold")
    right.set(ylim=(.909, .945), yticks=[.91, .92, .93, .94])
    right.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    right.axhline(p[0]["enclosed"], color=TEAL, lw=1.6, ls="--")
    right.text(.02, .85, "Reference  93.75%", color=TEAL, transform=right.transAxes)
    t = np.array(feedback["time"])/np.pi
    right.step(t, feedback["charge_lower"], where="pre", color=INK, lw=2.)
    right.text(.02, .07, "With a wave, at least 91.7%", color=INK, transform=right.transAxes)
    fig.text(.087, .042, "The stepped line is a lower bound. The holding current and the required central energy remain unexplained.",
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
