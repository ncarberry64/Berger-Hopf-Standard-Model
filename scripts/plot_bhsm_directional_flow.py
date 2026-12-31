"""Compare the formation and persistence experiments at their own resolved scales."""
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
OUTPUT = ROOT/"artifacts/systems/directional_flow.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    cases = data["cases"]
    old = json.loads((OUTPUT.parent/"radial_induction.json").read_bytes())
    scalar = old["results"]["trials"]["unchanged"]["trace"]
    base, push = (cases[k]["trace"] for k in ("base", "push"))
    t = np.array(scalar["cycles"])
    fig = plt.figure(figsize=(10.5, 8.3), facecolor="white")
    fig.text(.115, .936, "Circulation persists more readily than it forms",
             fontsize=18, weight="bold", color=INK)
    fig.text(.115, .888, "BHSM    /    Two starting states in the same optical parent over eight cycles",
             fontsize=11.5, color=MUTED)
    panels = [fig.add_axes([.115, y, .83, h]) for y, h in ((.63, .16), (.395, .14), (.16, .14))]
    for i, ax in enumerate(panels):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10)
        ax.set(xlim=(0, 8), xticks=np.arange(9))
        ax.grid(color="#d9e3eb", lw=.65)
        if i < 2:
            ax.tick_params(labelbottom=False)
    top, mid, bot = panels
    def title(ax, s):
        ax.set_title(s, loc="left", pad=13, fontsize=11.4, weight="bold", color=INK)
    title(top, "Starting together   /   Share in the circulating pattern")
    top.set(ylim=(.06, .10), yticks=[.06, .07, .08, .09, .10])
    top.yaxis.set_major_formatter(PercentFormatter(1., decimals=0))
    top.plot(t, scalar["weights"], color="#9a573b", lw=1.1)
    top.plot(t, base["weight"], color=TEAL, lw=1.5)
    top.text(4.97, .094, "With rotation and pressure", color=TEAL, weight="bold", fontsize=10)
    top.text(2.55, .0621, "Radial response alone", color="#9a573b", weight="bold", fontsize=10)
    title(mid, "Starting in circulation, then disturbed   /   Same measure on a finer scale")
    mid.set(ylim=(.999, .99925), yticks=[.999, .9991, .9992])
    mid.yaxis.set_major_formatter(PercentFormatter(1., decimals=2))
    mid.plot(t, push["weight"], color=TEAL, lw=1.35)
    title(bot, "After the same disturbance   /   Net charge in the child half, in units of the added charge")
    bot.plot(t, push["charge"], color=BLUE, lw=1.2)
    bot.set(ylim=(.96, .976), yticks=[.960, .965, .970, .975])
    for ax, y in zip(panels, (base["weight"], push["weight"], push["charge"])):
        ax.scatter(t[::64], y[::64], color=BLUE if ax == bot else TEAL, s=21, zorder=3)
    bot.set_xlabel("Optical cycles", color=MUTED, labelpad=6, fontsize=10)
    fig.text(.115, .047, "Dots mark whole cycles. The circulating share is the squared overlap with the stationary wave.",
             color=MUTED, fontsize=10)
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
