"""Show the finite pulse experiment from the two moving launches only."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1]/"artifacts/systems/moving_response.png"
INK, GREY, PAPER = "#152e46", "#4a6171", "#fcfaf5"
BLUE, TEAL, RUST = "#2d579a", "#006e65", "#a64921"


def render():
    data = json.loads(OUT.with_suffix(".json").read_bytes())
    rows = data["results"]["flights"]
    names = [("e", "Electron"), ("mu", "Muon"), ("tau", "Tau")]
    fig = plt.figure(figsize=(10.5, 7.3), facecolor=PAPER)

    def label(x, y, text, size=10, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", weight=weight)

    def panel(y, h, limits, ticks, labels):
        ax = fig.add_axes([.195, y, .53, h], facecolor=PAPER)
        ax.set(xlim=limits, ylim=(-.5, 2.5), xticks=ticks, xticklabels=labels, yticks=[])
        ax.grid(axis="x", color="#dde4e4", lw=.8)
        ax.axvline(0, color=GREY, lw=1.2)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=GREY, labelsize=9)
        return ax

    label(.06, .954, "BHSM     /     MOVING SURFACE     /     TRIPS 1156–1158", 10, TEAL, "bold")
    label(.058, .89, "The same pulse gives a different response one trip later", 17, weight="bold")
    label(.06, .83, "Change in circulating current one trip after a magnetic pulse, per unit pulse area", 11, GREY)
    for x, turn, color in [(.798, "At 1156", BLUE), (.908, "At 1157", RUST)]:
        label(x, .768, turn, 10, color, "bold", "center")
    ax = panel(.505, .24, (-.205, .31), [-.2, -.1, 0., .1, .2, .3],
               ["−0.2", "−0.1", "0", "0.1", "0.2", "0.3"])
    for j, (key, name) in enumerate(names):
        y = .505+.08*(2.5-j)
        label(.06, y, name, 11, weight="bold")
        a, b = [launch["magnetic"]["at_returns"][1][2] for launch in rows[key]["launches"]]
        for x, yy, value, color in [(.798, .11, a, BLUE), (.908, -.11, b, RUST)]:
            ax.plot([0, value], [2-j+yy]*2, color=color, lw=2)
            ax.scatter(value, 2-j+yy, color=color, s=27, zorder=4)
            label(x, y, f"{value:+.5f}".replace("-", "−"), 10.5, color, "bold", "center")

    label(.058, .405, "Restoring the current still leaves a field disturbance", 16, weight="bold")
    label(.06, .348, "Change in the Hopf potential at 1158 as a share of the change without the second pulse", 10.5, GREY)
    ax = panel(.12, .195, (-11, 36), [-10, 0, 10, 20, 30], ["−10%", "0", "10%", "20%", "30%"])
    for j, (key, name) in enumerate(names):
        y = .12+.065*(2.5-j)
        label(.06, y, name, 11, weight="bold")
        value = 100*rows[key]["recovery"]["with_magnetic"]["fraction_left"]
        color = RUST if value < 0 else TEAL
        ax.barh(2-j, value, height=.42, color=color, zorder=3)
        label(.76, y, f"{value:+.2f}%".replace("-", "−"), 11, color, "bold")
    label(.06, .041, "The second pulse cancels two scalar readings and the current to first order. A negative share means reversal.", 9.4, GREY)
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
    blob = render()
    if render() != blob:
        raise SystemExit("Inconsistent rendering")
    if args.write:
        OUT.write_bytes(blob)
    if blob != OUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUT.name)
