"""Two ways for equal and opposite charge profiles to meet."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/capture.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    trace = data["contact"]["trace"]
    x = np.array(trace["alignment"])
    fig = plt.figure(figsize=(10.5, 8.6), facecolor="white")
    fig.text(.11, .934, "Equal charge cancellation, two different outcomes",
             fontsize=17.3, weight="bold", color=INK)
    fig.text(.11, .894, "BHSM    /    Compare the same two charge profiles as their axes come together",
             fontsize=11.3, color=MUTED)
    panels = [fig.add_axes([.11, y, .80, .154]) for y in (.665, .415, .165)]
    for i, ax in enumerate(panels):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10)
        ax.set(xlim=(0, 1), xticks=[0, .25, .5, .75, 1])
        ax.grid(color="#d9e3eb", lw=.65)
        if i != 2:
            ax.tick_params(labelbottom=False)
    top, mid, bot = panels
    def title(ax, s):
        ax.set_title(s, loc="left", pad=13, fontsize=11.7, weight="bold", color=INK)
    title(top, "Charge in the child half, in units of the added charge")
    top.set(ylim=(-.04, 1.04), yticks=[0, .5, 1])
    top.plot(x, trace["charge"], color=BLUE, lw=2.4)
    top.text(.535, .72, "Same in both cases", color=BLUE, weight="bold", fontsize=10.4)
    title(mid, "Current along the original loops, relative to its starting value")
    mid.set(ylim=(-.045, 1.08), yticks=[0, .5, 1])
    mid.plot(x, 1-x, color=TEAL, lw=2.4)
    mid.plot(x, 1+0*x, color=RED, lw=2.4)
    mid.text(.575, .764, "Opposing flows", color=RED, weight="bold", fontsize=10.5)
    mid.text(.19, .385, "Flows moving together", color=TEAL, weight="bold", fontsize=10.5)
    title(bot, "Change in total energy relative to separated paths, in thousandths of an optical unit")
    for key, color in (("together", TEAL), ("opposed", RED)):
        y = np.array(trace[key])
        bot.plot(x, 1.e3*(y-y[0]), color=color, lw=2.4)
    bot.axhline(0, lw=.8, color=MUTED, ls="--", zorder=0)
    bot.set(ylim=(-2.61, .76), yticks=[-2, -1, 0])
    bot.text(.56, -1.95, "Opposing flows", color=RED, weight="bold", fontsize=10.3)
    bot.set_xticklabels(["Separated", "0.25", "0.50", "0.75", "Coincident"])
    bot.set_xlabel("Squared alignment of the two axes", color=MUTED, labelpad=6, fontsize=10.3)
    fig.text(.11, .043, "These are static comparisons. Moving between them requires angular momentum exchange with the parent.",
             color=MUTED, fontsize=10.2)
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
