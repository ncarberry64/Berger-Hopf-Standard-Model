"""Plot the closed angular response and its angular momentum and work balances."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/returning_flow.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    closed = data["closed"]
    fill, kick = closed["launch"], closed["reversal"]
    t = np.array(closed["turns"])
    fig = plt.figure(figsize=(11, 8.5), facecolor="#fbfaf6")

    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.07, .947, "BHSM     /     RETURNING FLOW                                    CLOSED OPTICAL PARENT", 10, TEAL, "bold")
    note(.07, .886, "What comes back after the flow is disturbed?", 21, INK, "bold")
    note(.07, .836, "The same population circulates. Each visit turns one quarter of the flow. The opposing current stays fixed.", 11, MUTED)
    note(.07, .773, "Current difference relative to its final value", 13, INK, "bold")
    ax = axes([.11, .466, .815, .263])
    ax.axhspan(-1.15, 0, color="#f4e9df")
    ax.axhline(0, lw=.9, color=MUTED)
    ax.axhline(1, lw=.9, color=TEAL, ls=":")
    ax.plot(t, kick["signal"], color=TEAL, lw=2.4, label="After reversal")
    ax.plot(t, fill["signal"], color=BLUE, lw=2.1, label="Starting from zero")
    ax.set(xlim=(0, 8), ylim=(-1.15, 2.1), yticks=[-1, 0, 1, 2], xticks=range(9))
    ax.set_xlabel("Elapsed time in full return periods", color=MUTED, fontsize=10, labelpad=6)
    ax.legend(ncol=2, loc="lower right", frameon=False, fontsize=10, labelcolor=INK, handlelength=3)
    note(.07, .355, "Work received by the support", 12.5, INK, "bold")
    ax = axes([.122, .157, .332, .153])
    w = 1000*np.array(kick["work"])
    ax.axhline(0, lw=.9, color=MUTED)
    ax.fill_between(t, w, 0, where=w>=0, interpolate=True, color=TEAL, alpha=.7)
    ax.fill_between(t, w, 0, where=w<=0, interpolate=True, color=RED, alpha=.7)
    ax.plot(t, w, color=INK, lw=1.15)
    ax.set(xlim=(0, 4), ylim=(-.32, .32), xticks=range(5), yticks=[-.25, 0, .25])
    ax.set_xlabel("First four periods after reversal", color=MUTED, fontsize=10, labelpad=5)
    ax.set_ylabel("Net work  ×  1,000", color=MUTED, fontsize=9, labelpad=3)
    note(.53, .355, "Disturbance cost after reversal", 12.5, INK, "bold")
    ax = axes([.59, .157, .335, .153])
    ax.semilogy(t, kick["budget"], color=TEAL, lw=2.2)
    ax.axhline(1., color=RED, lw=1.15, ls="--")
    ax.text(4.75, 1.6, "Cost to reach zero", fontsize=9, color=RED, ha="center")
    ax.set(xlim=(0, 8), ylim=(1.e-5, 7.), xticks=range(0,9,2), yticks=[1., .01, .0001])
    ax.set_xlabel("Full return periods", color=MUTED, fontsize=10, labelpad=5)
    note(.07, .052, "Linear angular model with equal inertias. Work is in optical units. The cost measures variation in the flow.", 10.5, MUTED)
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
