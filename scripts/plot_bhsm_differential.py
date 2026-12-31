"""Angular circulation and the persisting distortion at fixed material."""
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
OUTPUT = ROOT/"artifacts/systems/differential.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    wave = results["wave"]
    t = np.array(wave["turns"])
    case = wave["histories"]["0.01_smooth_plus"]
    vals = case["samples"]
    fig = plt.figure(figsize=(11., 7.3), facecolor="white")
    fig.text(.108, .925, "The field keeps turning while local momentum changes sign",
             fontsize=17, color=INK, weight="bold")
    fig.text(.108, .869, "BHSM    /    One angular disturbance on a held material profile    /    Four reference turns",
             fontsize=11, color="#496377")
    top, bottom = [fig.add_axes([.108, y, .827, .225]) for y in (.533, .18)]
    for ax in (top, bottom):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(axis="both", length=0, pad=6, colors="#496377")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=.85)
        ax.set(xlim=(0, 4.), xticks=np.arange(0., 4.1, .5))
    top.set_title("Angular momentum inside the cut", loc="left", pad=14,
                  color=INK, weight="bold", fontsize=12)
    top.text(1, 1.125, "Model units × 1,000", transform=top.transAxes, color="#496377", ha="right")
    top.tick_params(labelbottom=False)
    local = 1000*np.array(vals["cut"])
    top.set(yticks=[-9,-6,-3,0,3], ylim=(-10.4,4.6))
    top.axhline(0., color=INK, lw=1.)
    top.plot(t, local, color=TEAL, lw=1.85)
    top.fill_between(t, local, 0., where=local>=0, color=TEAL, alpha=.14, interpolate=True)
    top.fill_between(t, local, 0., where=local<=0, color=TEAL, alpha=.07, interpolate=True)
    bottom.set_title("Distortion of the electric and magnetic pattern", loc="left", pad=14,
                     color=INK, weight="bold", fontsize=12)
    bottom.text(1, 1.125, "Relative to the initial disturbance", transform=bottom.transAxes,
                color="#496377", ha="right")
    bottom.plot(t, vals["error"], color=BROWN, lw=1.85)
    bottom.set(ylim=(0., 1.32), yticks=[0,.25,.50,.75,1.,1.25])
    bottom.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    bottom.set_xlabel("Turns since the disturbance", labelpad=8, color=INK)
    fig.text(.108, .048, "Charge remains zero at every depth. The pattern stays oriented, but the distortion repeatedly returns.",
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
