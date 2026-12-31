"""Measured motion along the unaltered continuation. No spectral trial states."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/moving_levels.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_name("motion_history.json").read_bytes())
    rows = data["periods"]
    results = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]["path"]

    def values(key):
        return np.array([row[key] for row in rows])

    t = values("turn")
    fig = plt.figure(figsize=(11, 9.1), facecolor="#fbfaf6")
    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.075, .951, "BHSM    /    CONTINUOUS MOTION                                     TRIPS 433 TO 864", 10, TEAL, "bold")
    note(.075, .898, "The differential persists as average losses fall", 20, INK, "bold")
    note(.075, .85, "One continuous release. All three panels use the same 432 trips around the optical parent.", 11, MUTED)
    def trip(rect):
        ax = axes(rect)
        ax.set(xlim=(432, 864), xticks=np.arange(432, 865, 72))
        for x in (576, 720):
            ax.axvline(x, color="#c3cdcf", ls=(0, (3, 3)), lw=.9)
        return ax

    note(.075, .788, "Weight in the charged state (%)", 12.6, INK, "bold")
    ax = trip([.122, .604, .80, .146])
    ends = np.array(results["endpoints"])[1:]
    ax.plot(t, 100*ends[:, 0], color=BLUE, lw=2.)
    ax.plot(t, 100*ends[:, 4], color=TEAL, lw=1.7)
    ax.axhline(62.5, color=MUTED, ls=(0, (4, 2)), lw=1)
    ax.set(ylim=(60,92), yticks=[60,70,80,90])
    ax.text(442, 86.5, "All positive levels   84.91%", color=BLUE, weight="bold", fontsize=9.5)
    ax.text(726, 76.5, "+6.5 level   82.12%", color=TEAL, weight="bold", fontsize=9.5)
    ax.text(442, 64.5, "62.5% suffices for charge protection and sustained motion while maintained", color=MUTED, fontsize=9)
    note(.075, .535, "Energy transferred to mixing per trip", 12.6, INK, "bold")
    note(.92, .535, "Thousandths of an optical energy unit", 10, MUTED, "normal", "right")
    ax = trip([.122, .355, .80, .142])
    lost = 1000*(values("contact")+values("shear"))
    ax.plot(t, lost, color="#c6855d", lw=1.2)
    ax.fill_between(t, 0, lost, color="#efded1", alpha=.72)
    ax.set(ylim=(0,5.45), yticks=[0,2,4])
    for block in results["blocks"]:
        left = block["summary"]["start"]-1
        y = block["losses"][1]*1000
        ax.hlines(y, left, left+144, color=RED, lw=2.2)
        ax.text(left+(31 if left == 432 else 69), 4.52 if left == 432 else y+.61, "Mean %.3f" % y, ha="center",
                color=RED, weight="bold", fontsize=9.7,
                bbox=dict(boxstyle="round,pad=.22", fc="#fbfaf6", ec="none", alpha=.9))
    note(.075, .284, "Strength of the mean spacetime differential", 12.6, INK, "bold")
    note(.92, .284, "Optical units multiplied by one million", 10, MUTED, "normal", "right")
    ax = trip([.122, .11, .80, .134])
    means = values("geometric_mean").reshape(36, 12, 7).mean(axis=1)
    field = 1.e6*np.linalg.norm(means, axis=1)
    ax.bar(t[::12]+5.5, field, width=10.3, color=TEAL)
    ax.set(ylim=(0,185), yticks=[0,60,120])
    ax.text(440, 167, "Each bar averages 12 trips before taking the magnitude.", color=MUTED, fontsize=9.4)
    ax.set_xlabel("Trip number", fontsize=9.5, color=MUTED, labelpad=6)
    note(.075, .022, "The field excludes uniform rotation. Every trip still loses energy, including a rise toward the end.", 9.8, MUTED)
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
