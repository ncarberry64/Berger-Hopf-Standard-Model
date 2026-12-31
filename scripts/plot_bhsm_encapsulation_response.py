"""Show the two different stationary responses from saved results only."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUTPUT = Path(__file__).resolve().parents[1]/"artifacts/systems/encapsulation_response.png"
INK, GREY, PAPER = "#152e46", "#4a6171", "#fcfaf5"
BLUE, TEAL, RUST = "#2d579a", "#006e65", "#a64921"


def render():
    results = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    steady = results["stationary"]
    names = ["Electron", "Muon", "Tau"]
    keys = ["e", "mu", "tau"]
    fig = plt.figure(figsize=(10.2, 7.35), facecolor=PAPER)

    def label(x, y, text, size=10, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", weight=weight)

    label(.07, .945, "BHSM     /     MOVING SURFACE     /     STATIONARY BRANCH", 10, TEAL, "bold")
    label(.068, .874, "Pressure changes much more than the mass coupling", 18, weight="bold")
    label(.07, .805, "Pressure sensitivity for the same small change in the mass parameter", 12, weight="bold")
    label(.07, .76, "Each step on the horizontal scale multiplies the response by ten.", 10, GREY)
    ax = fig.add_axes([.21, .528, .56, .188], facecolor=PAPER)
    ax.set(xlim=(-4.05, 0), ylim=(-.5, 2.5), xticks=range(-4, 1),
           xticklabels=["0.0001", "0.001", "0.01", "0.1", "1"], yticks=[])
    ax.grid(axis="x", color="#ced7d9")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=GREY, labelsize=9)
    for j, key in enumerate(keys):
        value = steady[key]["pressure_slope_norm"]
        y = .528+(.188/3)*(2.5-j)
        label(.07, y, names[j], 11, BLUE, "bold")
        label(.928, y, f"{value:.6f}", 11, BLUE, "bold", "right")
        ax.plot([-4.05, np.log10(value)], [2-j]*2, color=BLUE, lw=2)
        ax.scatter(np.log10(value), 2-j, color=BLUE, s=62, zorder=4)
    label(.07, .422, "Spatial mismatch between the two parts of the charged state", 12, weight="bold")
    label(.07, .372, "The bars use the same linear scale. The minimum assumes overlap alone corrects the original masses.", 10, GREY)
    values = results["comparisons"]["tree"]["mismatch_lower_to_match"]
    for j, key in enumerate(keys[:2]):
        y = .291-.109*j
        label(.07, y, names[j], 11, BLUE, "bold")
        for shift, val, color, desc in [(.019, values[j], RUST, "minimum"),
                                        (-.019, steady[key]["mismatch"], TEAL, "calculated")]:
            ax = fig.add_axes([.21, y+shift-.011, .47, .022], facecolor=PAPER)
            ax.barh(.5, .27, height=1, color="#e4e9e8")
            ax.barh(.5, val, height=1, color=color)
            ax.set(xlim=(0, .27), ylim=(0, 1))
            ax.set_axis_off()
            label(.7, y+shift, f"{val:.6f}   {desc}", 10, color, "bold")
    label(.07, .061, "The pressure derivatives use optical units. The mismatch is dimensionless. Neither quantity is a measured mass.", 9.2, GREY)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=130, metadata={"Software": "BHSM"})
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
    print("Verified", OUTPUT.name)
