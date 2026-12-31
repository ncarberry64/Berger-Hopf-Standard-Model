"""Compare local recovery windows and retained parent disturbance using only saved numbers."""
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
OUT = BASE/"sustained_motion.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    rows = json.loads((BASE/"sustained_motion.json").read_bytes())["results"]["segments"]["whole"]
    fig = plt.figure(figsize=(11.5, 8.75), facecolor="white")
    def label(x, y, msg, size=10, color=INK, bold=False):
        fig.text(x, y, msg, va="center", fontsize=size, color=color, weight="bold" if bold else "normal")

    label(.056, .95, "Does the parent keep restoring the same pattern?", 20, bold=True)
    label(.056, .901, "The initial direction changed at trip 1158. Both signs of each turn continue from 1174 without further intervention.", 10.7, MUTED)
    label(.056, .838, "A    Differences from the moving electron trial", 13, bold=True)
    label(.056, .799, "Four-trip RMS compared with the original four trips", 10, MUTED)
    for x, name, color in [(.51, "Excitation", TEAL), (.63, "Magnetic field", BLUE), (.79, "Pressure", ORANGE)]:
        label(x, .799, name, 10.5, color, True)
    label(.056, .444, "B    Energy in the surface disturbance", 13, bold=True)
    label(.056, .405, "Each component compared with its value at 1174", 10, MUTED)
    for x, name, color in [(.51, "Diagonal", PURPLE), (.63, "Shear", BLUE), (.79, "Combined", INK)]:
        label(x, .405, name, 10.5, color, True)

    def axes(x, y, lim, ticks):
        ax = fig.add_axes([x, y, .39, .196])
        ax.set_xlim(1174, 1430)
        ax.set_xticks([1174, 1238, 1302, 1366, 1430])
        ax.set_ylim(*lim)
        ax.set_yticks(ticks)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.tick_params(length=0, colors=MUTED, pad=6, labelsize=9.5)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color=GRID)
        ax.axhline(1., color=MUTED, lw=.9)
        return ax

    for j, (prefix, name) in enumerate([("total", "Turn along full acceleration"),
                                        ("ray", "Turn along returning force")]):
        x = .085+j*.475
        label(x, .741, name, 11, bold=True)
        top = axes(x, .519, (.59, 1.07), [.6, .8, 1.])
        bottom = axes(x, .161, (.44, 1.61), [.5, .75, 1., 1.25, 1.5])
        for sign in ("plus", "minus"):
            arm = rows[prefix+"_"+sign]
            style = dict(ls="-" if sign == "plus" else "--", lw=2 if sign == "plus" else 1.3,
                         clip_on=False)
            for k, color in [("column", TEAL), ("magnetic", BLUE), ("pressure", ORANGE)]:
                top.plot(np.arange(1178, 1431, 4), arm["gains"][k], color=color, **style)
            energy = np.array(arm["energy"])
            for seq, color in zip([*energy.T, energy.sum(axis=1)], [PURPLE, BLUE, INK], strict=True):
                bottom.plot(np.arange(1174, 1431, 16), seq/seq[0], color=color, **style)
        label(x, .093, ["Diagonal energy rises in all 16 intervals.", "Diagonal energy falls in all 16 intervals."][j],
              10.5, PURPLE, True)
    label(.056, .04, "BHSM   /   Optical round trips     •     Solid and dashed curves show opposite initial turns. Nearly equal curves overlap.", 9.6, MUTED)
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
