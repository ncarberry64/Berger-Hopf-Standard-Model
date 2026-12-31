"""Show reversible exchange, mixing and the angular beat of the matched release."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/cycle_test.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    rows = data["beat"]["matched"]["periods"]
    def values(key):
        return np.array([row[key] for row in rows])
    t = values("turn")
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

    note(.07, .949, "BHSM    /    CYCLE TEST                                         MATCHED INITIAL MOTION", 10, TEAL, "bold")
    note(.07, .888, "Energy comes back, but the cycle stays open", 21, INK, "bold")
    note(.07, .837, "Material and incoming flow start with no slip at the contact. No extra energy enters during the 36 trips.", 10.9, MUTED)
    note(.07, .776, "Net energy transferred on each trip", 13, INK, "bold")
    ax = axes([.125, .521, .797, .215])
    y = values("net_to_parent")
    ax.bar(t, np.where(y > 0, y, 0), width=.77, color=BLUE, label="To the parent")
    ax.bar(t, np.where(y < 0, y, 0), width=.77, color=TEAL, label="Back to the excitation")
    ax.axhline(0, color=INK, lw=.8)
    ax.set(xlim=(0, 37), ylim=(-.05, .125), xticks=[1, 6, 12, 18, 24, 30, 36],
           yticks=[-.04, 0, .04, .08, .12])
    ax.set_xlabel("Trip around the parent", fontsize=10, color=MUTED, labelpad=6)
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.032, 1.07), ncol=2, columnspacing=1.3, labelcolor=INK, fontsize=9.4, handlelength=1.1)
    note(.07, .397, "Cumulative energy balance", 12.7, INK, "bold")
    note(.553, .397, "Momentum beat per trip", 12.7, INK, "bold")
    ax = axes([.117, .16, .337, .186])
    cumulative = values("cumulative_to_parent")
    loss = values("cumulative_loss")
    ax.plot(t, cumulative, color=BLUE, lw=1.95, label="Net to parent")
    ax.plot(t, loss, color=RED, lw=1.95, label="Lost to mixing")
    ax.plot(t, cumulative-loss, color=TEAL, lw=1.7, label="Still stored")
    ax.set(xlim=(1, 36), ylim=(-.05, 1.43), xticks=[1, 12, 24, 36], yticks=[0, .4, .8, 1.2])
    ax.legend(frameon=False, loc="upper left", fontsize=8.6, labelcolor=INK, handlelength=1.3)
    ax.set_xlabel("Trip number", fontsize=9.6, color=MUTED, labelpad=5)
    ax = axes([.59, .16, .336, .186])
    ax.plot(t, values("source"), color=INK, lw=2.1, label="Observed magnitude")
    ax.plot(t, values("beat_lower_estimate"), color=RED, lw=1.7, label="Estimated lower bound")
    ax.axhline(0, color=TEAL, lw=1.6, ls="--")
    ax.text(18.5, .45, "Required for a closed cycle", ha="center", fontsize=9, color=TEAL)
    ax.set(xlim=(1, 36), ylim=(-.25, 6.6), xticks=[1, 12, 24, 36], yticks=[0, 2, 4, 6])
    ax.legend(frameon=False, loc="center", bbox_to_anchor=(.5, .48), fontsize=8.8,
              labelcolor=INK, handlelength=1.4)
    ax.set_xlabel("Trip number", fontsize=9.6, color=MUTED, labelpad=5)
    note(.07, .046, "The beat is the angular momentum component that oscillates twice per trip. All values use optical model units.", 10, MUTED)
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
