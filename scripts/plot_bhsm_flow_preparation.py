"""Compare passive formation, best initial steering and a disturbed circulating state."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/flow_preparation.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    cases = data["coupled"]["runs"]
    passive = cases["neutral"]["trace"]
    joint = cases["joint"]["trace"]
    push = cases["push"]["trace"]
    t = np.array(passive["turns"])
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

    note(.07, .947, "BHSM     /     FLOW PREPARATION                             MOVING MATERIAL LAYER", 10, TEAL, "bold")
    note(.07, .887, "Does a better start lead to capture?", 22, INK, "bold")
    note(.07, .837, "Two releases start with the same budget. The second uses the shape and flow that favor the earliest growth.", 11, MUTED)
    note(.07, .778, "Mixing cost during the first return", 13, INK, "bold")
    ax = axes([.104, .49, .818, .246])
    ax.axhline(1000*cases["neutral"]["margin"], color=INK, lw=1.1, ls="--")
    ax.text(.78, 2.45, "Available margin", fontsize=10, color=INK, ha="center")
    for case, col, label in [(passive, RED, "Initially undeformed"), (joint, BLUE, "Best initial steering")]:
        ax.plot(t, np.array(case["loss"])*1000, color=col, lw=2.35, label=label)
    ax.set(xlim=(0, 1), ylim=(-.2, 14), yticks=range(0,15,3), xticks=[0,.25,.5,.75,1])
    ax.set_xlabel("Fraction of one full return period", color=MUTED, fontsize=10, labelpad=5)
    ax.set_ylabel("Mixing cost  ×  1,000", color=MUTED, fontsize=9, labelpad=5)
    ax.legend(loc="upper left", frameon=False, fontsize=10, labelcolor=INK)
    note(.07, .365, "Circulating share during formation", 12.3, INK, "bold")
    ax = axes([.104, .159, .35, .161])
    for case, col in [(passive, RED), (joint, BLUE)]:
        ax.plot(t, np.array(case["share"])*100, color=col, lw=1.85)
    ax.set(xlim=(0, 2), ylim=(6.4, 7.8), xticks=[0, .5, 1, 1.5, 2], yticks=[6.5,7,7.5],
           yticklabels=["6.5%", "7%", "7.5%"])
    ax.set_xlabel("Full return periods", color=MUTED, fontsize=10, labelpad=5)
    note(.53, .365, "Share after a small disturbance", 12.3, INK, "bold")
    ax = axes([.601, .159, .321, .161])
    ax.plot(push["turns"], np.array(push["share"])*100, color=TEAL, lw=1.4)
    ax.set(xlim=(0, 8), ylim=(99.895, 99.925), xticks=range(0,9,2),
           yticks=[99.90,99.91,99.92], yticklabels=["99.90%","99.91%","99.92%"])
    ax.set_xlabel("Full return periods", color=MUTED, fontsize=10, labelpad=5)
    note(.07, .050, "The lower panels use different scales. Share measures overlap with the circulating column in the optical model.", 10.5, MUTED)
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
