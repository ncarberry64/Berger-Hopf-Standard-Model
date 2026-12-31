"""Plot the generated current and the cost of formation in two angular planes."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/opposing_current.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    results = data["response"]
    cases = results["runs"]
    neutral = cases["neutral"]
    launch = neutral["trace"]
    t = np.array(launch["turns"])
    fig = plt.figure(figsize=(11, 8.5), facecolor="#fbfaf6")

    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.07, .947, "BHSM     /     OPPOSING CURRENT                            TWO ANGULAR DIRECTIONS", 10, TEAL, "bold")
    note(.07, .886, "Can the flow build the current it can preserve?", 21, INK, "bold")
    note(.07, .835, "The charged pair and field now respond to the parent. Only one angular direction meets the moving face.", 11, MUTED)
    note(.07, .774, "Leading angular moment of the charged pair and field", 13, INK, "bold")
    ax = axes([.11, .49, .815, .242])
    ax.axhline(0, lw=.9, color=MUTED)
    ax.axhline(results["equilibria"]["rigid"]["moment"], lw=.95, color=TEAL, ls=":")
    ax.plot(t, launch["moment"], color=RED, lw=1.65, label="Launch with zero electric current")
    push = cases["push"]["trace"]
    ax.plot(push["turns"], push["moment"], color=TEAL, lw=2.3, label="Disturbed circulating state")
    ax.set(xlim=(0, 4), ylim=(-11, 16), yticks=[-10, -5, 0, 5, 10, 15], xticks=range(5))
    ax.set_xlabel("Elapsed time in full return periods", color=MUTED, fontsize=10, labelpad=5)
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, -.22),
              frameon=False, fontsize=10, labelcolor=INK)
    note(.07, .345, "Why the neutral launch misses", 12, INK, "bold")
    ax = axes([.105, .15, .345, .151])
    ax.plot(t, 1000*np.array(launch["loss"]), color=RED, lw=2.1)
    ax.axhline(1000*neutral["initial_excess"], color=INK, lw=1.1, ls="--")
    ax.text(.38, 9.2, "Available margin", fontsize=9, color=INK, ha="center")
    ax.set(xlim=(0, 1), ylim=(0, 20), xticks=[0, .25, .5, .75, 1], yticks=[0, 5, 10, 15, 20])
    ax.set_xlabel("First period", color=MUTED, fontsize=10, labelpad=5)
    ax.set_ylabel("Mixing cost  ×  1,000", color=MUTED, fontsize=9, labelpad=3)
    note(.53, .345, "Recovery after a reversal", 12, INK, "bold")
    ax = axes([.588, .15, .341, .151])
    run = cases["rigid_reverse"]["trace"]
    ax.axhline(1., lw=1, color=MUTED, ls=":")
    ax.axhline(0., lw=.8, color=MUTED)
    ax.plot(run["turns"], np.array(run["signal"])/results["equilibria"]["rigid"]["signal"],
            color=TEAL, lw=2.2)
    ax.set(xlim=(0, 8), ylim=(-1.2, 1.8), xticks=range(0,9,2), yticks=[-1, 0, 1])
    ax.set_xlabel("Full return periods", color=MUTED, fontsize=10, labelpad=5)
    ax.set_ylabel("Fraction of steady value", color=MUTED, fontsize=9, labelpad=3)
    note(.07, .046, "Optical model with rigid initial flow. The mixing cost tracks lost variation in the flow. It is not heat.", 10.5, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=135, metadata={"Software": "BHSM"})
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
