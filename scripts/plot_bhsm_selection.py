"""Distinguish radial recurrence from restoration and angular growth."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/selection.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    radial = results["radial"]
    live = radial["strong"]["history"]
    t = np.array(live["time_over_pi"])
    fig = plt.figure(figsize=(10.7, 8.4), facecolor="white")
    fig.text(.10, .932, "A repeating motion can still miss equilibrium", fontsize=19,
             color=INK, weight="bold")
    fig.text(.10, .883, "BHSM   /   Two independent disturbances of the same stationary configuration",
             fontsize=11.5, color="#496377")
    top = fig.add_axes([.10, .576, .82, .198])
    bottom = fig.add_axes([.10, .179, .82, .222])
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#496377", labelsize=10)
        ax.grid(axis="y", color=GRID, lw=.75)
    top.set_title("Radial push     /     Distance between charged states", loc="left",
                  color=INK, fontsize=12, pad=22, weight="bold")
    top.set(xlim=(0, 2), ylim=(-.003, .068), xticks=[0, .5, 1, 1.5, 2],
            xticklabels=["Launch", "π/2", "π", "3π/2", "2π"], yticks=[0, .02, .04, .06])
    top.plot(t, live["launch_defect"], color=TEAL, lw=2.4)
    top.plot(t, live["distance"], color=BROWN, lw=2.2)
    top.scatter([2,2], [live["launch_defect"][-1], live["distance"][-1]],
                s=33, color=[TEAL, BROWN], clip_on=False)
    top.text(0, 1.035, "From disturbed launch", color=TEAL, fontsize=10.5, transform=top.transAxes)
    top.text(.34, 1.035, "From stationary state", color=BROWN, fontsize=10.5, transform=top.transAxes)
    top.text(.98, .039, "0.03125", color=BROWN, fontsize=10, ha="center")
    top.set_xlabel("Elapsed optical time", labelpad=7, color="#496377")
    bottom.set_title("Four peaks around the loop     /     Relative disturbance amplitude", loc="left",
                     color=INK, fontsize=12, pad=16, weight="bold")
    cycles = np.linspace(0.,800.,401)
    bottom.set(xlim=(0,810), ylim=(.96, 2.50), yticks=[1.,1.5,2.,2.5],
               xticks=[0, 200, 400, 600, 800])
    for rate, color in [(results["joint"]["angular_growth_without_metric"], BLUE),
                        (results["joint"]["angular_growth_with_scalar_metric"], TEAL)]:
        amps = np.exp(rate*cycles*2*np.pi)
        bottom.plot(cycles, amps, color=color, lw=2.6)
        bottom.scatter(800, amps[-1], s=30, color=color)
    bottom.text(85, 2.15, "Fixed geometry", color=BLUE, weight="bold")
    bottom.text(85, 1.91, "Responding parent", color=TEAL, weight="bold")
    bottom.set_xlabel("Intervals of 2π in optical time", labelpad=9, color="#496377")
    fig.text(.10, .066, "The upper curves follow one numerical cycle. The lower curves extrapolate linear growth rates from a tiny disturbance.",
             color="#496377", fontsize=10)
    fig.text(.10, .036, "The parent response includes local clock and scale changes. Further gravitational effects remain open.",
             color="#496377", fontsize=10)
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
