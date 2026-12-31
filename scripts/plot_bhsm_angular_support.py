"""Show angular organization and the persistence of distortion."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/angular_support.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    study = data["results"]["formation"]
    prof = study["profiles"]
    fig = plt.figure(figsize=(10.6, 6.5), facecolor="white")
    fig.text(.09, .916, "A pattern can balance and still fail to recover",
             fontsize=19, color=INK, weight="bold")
    fig.text(.09, .863, "BHSM   /   Spacetime around one excitation   /   Conditional calculation",
             fontsize=11, color="#496377")
    left, right = [fig.add_axes([x, .25, .36, .46]) for x in (.09, .58)]
    for ax in (left, right):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="both", length=0, pad=6, colors="#496377")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=.85)
    left.set_title("Where the motion is concentrated", loc="left", pad=27, color=INK,
                   weight="bold", fontsize=13)
    left.text(0, 1.04, "Magnitude per unit depth, equal total areas",
              transform=left.transAxes, color="#496377")
    x = prof["depth"]
    left.fill_between(x, prof["previous"], prof["wave"], color="#f9dfc9")
    left.plot(x, prof["previous"], color=BROWN, lw=2.4, label="Earlier return")
    left.plot(x, prof["wave"], color=BLUE, lw=3.3, label="Circulation")
    left.plot(x, prof["shared"], color=TEAL, lw=2, ls=(0, (3, 2)), label="Shared trial")
    left.legend(loc="upper right", frameon=False, fontsize=10, labelcolor="linecolor")
    left.set(xticks=[0, .5, 1.], xticklabels=["Middle", "Halfway", "Tip"],
             xlim=(0, 1), ylim=(0, 2.6))
    right.set_title("How much distortion remains", loc="left", pad=27, color=INK,
                    weight="bold", fontsize=13)
    right.text(0, 1.04, "Relative to launch, enlarged vertical scale",
               transform=right.transAxes, color="#496377")
    right.axhline(1., color=INK, lw=1.1, ls=":")
    for sign, color, label in [("plus", TEAL, "Positive impulse"), ("minus", BROWN, "Negative impulse")]:
        values = study["pulses"]["in_"+sign]["samples"]["error"]
        right.plot(study["trips"], values, color=color, lw=2, label=label)
    right.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    right.set(xlim=(0, 2.), xticks=[0, .5, 1, 1.5, 2.])
    right.set_xlabel("Round trips", labelpad=9, color=INK)
    right.set_ylim(.999, 1.013)
    right.legend(loc="upper center", ncols=2, columnspacing=1.1, frameon=False, fontsize=9, labelcolor="linecolor")
    fig.text(.09, .071, "The shared trial closely follows the earlier circulation. The shading shows the earlier mismatch.",
             fontsize=10, color="#496377")
    fig.text(.09, .034, "Both impulses use the larger saved energy. Full recovery would bring the distortion to zero.",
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
