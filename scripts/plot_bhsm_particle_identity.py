"""How much charge survives inside a moving enclosure?"""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"particle_identity.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"particle_identity.json").read_bytes())
    obs = data["native_trace"]
    main = data["cases"]["e"]
    t = np.linspace(0., 1., 385)
    fig = plt.figure(figsize=(11.6, 8.3), facecolor="white")
    def label(x, y, msg, size=10, color=INK, bold=False):
        fig.text(x, y, msg, va="center", fontsize=size, color=color, weight="bold" if bold else "normal")

    def style(ax):
        ax.grid(axis="y", color=GRID, lw=.7)
        ax.set_axisbelow(True)
        for line in ax.spines.values():
            line.set_visible(False)
        ax.tick_params(length=0, labelsize=9, colors=MUTED, pad=5)
        ax.set_xticks([0., .25, .50, .75, 1.], ["0", "¼", "½", "¾", "1"])
        ax.set_xlim(0., 1.)

    label(.055, .949, "What stays inside a moving boundary?", 21, bold=True)
    label(.055, .901, "One new optical trip   /   1430 to 1431      •      Original electron trial, normalized occupations", 11, MUTED)
    label(.055, .839, "A    A changing shape cannot retain all the separated charge", 13, bold=True)
    top = fig.add_axes([.095, .582, .85, .207])
    style(top)
    top.set_ylim(.68, 1.01)
    top.set_yticks([.7, .8, .9, 1.])
    top.plot(t, obs["center"], color=ORANGE, lw=1.8, label="Central cut")
    top.plot(t, obs["arbitrary"], color=BLUE, lw=1.8, label="Best possible region")
    top.axhline(.75, color=MUTED, lw=.9, ls=(0, (4, 4)))
    top.text(.995, .759, "0.75", va="bottom", ha="right", fontsize=9, color=MUTED)
    i = main["snapshot_index"]
    top.scatter(t[i], obs["arbitrary"][i], color=BLUE, s=32, zorder=4)
    top.annotate(f'{obs["arbitrary"][i]:.3f}', (t[i], obs["arbitrary"][i]), (.146, .69),
                 arrowprops=dict(arrowstyle="-", color=BLUE), fontsize=10, color=BLUE, ha="center")
    top.legend(loc="upper left", bbox_to_anchor=(-.01, 1.025), ncol=2, frameon=False,
               labelcolor=INK, fontsize=9)
    label(.095, .509, "The two curves mostly coincide. At the marked sample, even a freely chosen region falls below 0.75.", 10, MUTED)
    label(.055, .439, "B    Charge moving with the flow", 12, bold=True)
    label(.055, .398, "Net charge as a share of the enclosed occupation", 10, MUTED)
    label(.54, .439, "C    Pressure must push both ways", 12, bold=True)
    label(.54, .398, "Required pressure impulse for the 0.50 charge loop", 10, MUTED)
    left, right = (fig.add_axes([x, .167, .378, .19]) for x in (.105, .565))
    style(left)
    style(right)
    for tag, mass, color in (("quarter", .25, TEAL), ("half", .5, PURPLE)):
        left.plot(t, np.array(obs[tag]["material_q"])/mass, lw=1.4, color=color, label=f"{mass:.2f} enclosed")
    left.set_ylim(.984, 1.001)
    left.set_yticks([.985, .99, .995, 1.])
    left.yaxis.set_major_formatter(PercentFormatter(1., decimals=1))
    left.legend(loc="upper left", bbox_to_anchor=(-.035, -.245), frameon=False,
                labelcolor=INK, fontsize=9, ncol=2, handlelength=1.5)
    z = obs["half"]
    v, a = np.array(z["speed"]), np.array(z["y"])
    dp = np.diff((2*np.sqrt(a*(1-a))*v/np.sqrt(1-v*v))[::6])
    width = 4*np.pi/64
    lo, hi = dp-width, dp+width
    colors = np.where(lo > 0, BLUE, np.where(hi < 0, ORANGE, "#AEBEC8"))
    right.axhline(0., color=MUTED, lw=.9)
    right.vlines((np.arange(64)+.5)/64, lo, hi, color=colors, lw=3)
    right.set_yticks([-1, -.5, 0, .5, 1])
    label(.558, .098, "Outward", 9.8, BLUE, True)
    label(.652, .098, "Inward", 9.8, ORANGE, True)
    label(.732, .098, "Either sign allowed", 9.8, MUTED)
    label(.055, .04, "Horizontal axes show fraction of a trip. Each bar bounds the impulse over 1/64 of a trip for a constant-tension skin.", 9.6, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=120, metadata={"Software": "BHSM"})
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
