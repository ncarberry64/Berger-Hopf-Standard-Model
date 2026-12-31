"""Compare one strong passage with gradual transfer of the same total pattern."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/pattern_transfer.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    b = data["band"]
    trace = b["trace_micro_units"]
    last = b["trials"][-1]
    fig = plt.figure(figsize=(11, 8.2), facecolor="#fbfaf6")

    def text(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=7)
        ax.set_axisbelow(True)
        return ax

    text(.07, .95, "BHSM    /    PATTERN TRANSFER                                    PROJECTED PARENT FLOW", 10, TEAL, "bold")
    text(.07, .89, "Can the local difference keep its direction?", 22, INK, "bold")
    text(.07, .84, "The same paths are redirected by the same total amount. Only the distribution across successive passages changes.", 10.5, MUTED)
    text(.07, .773, "Signed difference after the last transfer", 13, INK, "bold")
    text(.93, .772, "Millionths per unit redirected fraction", 10, MUTED, ha="right")
    ax = axes([.115, .448, .81, .283])
    t = trace["after_over_pi"]
    ax.axhspan(-10, 0, color="#f7e8de")
    ax.grid(axis="y", color="#d8dfe0", lw=.7)
    ax.axhline(0, color=INK, lw=1)
    ax.plot(t, trace["single"], color=RED, lw=1.8, label="One passage")
    ax.plot(t, trace["seven"], color=TEAL, lw=2.5, label="Seven equal passages")
    ax.axhline(last["seven_floor"]*1.e6, color=TEAL, ls="--", lw=1.3, label="Seven-passage lower bound")
    ax.set(xlim=(0, 4), ylim=(-10, 38), yticks=range(-10, 40, 10), xticks=np.arange(0, 4.1, .5))
    ax.set_xlabel("Elapsed time in undisturbed radial return periods", color=MUTED, labelpad=5, fontsize=10)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, -.225), frameon=False,
              fontsize=10, labelcolor=INK, handlelength=3)
    text(.07, .30, "Work needed to prepare the pattern", 13, INK, "bold")
    text(.93, .30, "Millionths per squared redirected fraction", 10, MUTED, ha="right")
    ax = axes([.296, .134, .625, .136])
    for i, (key, label, color) in enumerate([("minimum_preparation", "Equilibrium cost", MUTED),
                                            ("seven_work", "Seven passages", TEAL),
                                            ("single_work", "One passage", RED)]):
        x = last[key]*1.e6
        ax.barh(i, x, height=.46, color=color)
        ax.text(-.65, i, label, ha="right", va="center", color=color, fontsize=10.5)
        ax.text(x+.5, i, f"{x:.2f}", ha="left", va="center", color=color, fontsize=10.5, weight="bold")
    ax.set(xlim=(0, 35), ylim=(-.5, 2.5), xticks=[], yticks=[])
    text(.07, .082, "The steady contribution is the same. Gradual transfer leaves less energy in oscillations that oppose it.", 11, INK)
    text(.07, .043, "Linear comparison through degree nine. The contact rule is an input. Seven passages are a sufficient example.", 10, MUTED)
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
