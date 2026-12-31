"""Compare level transfer, separation and losses for the saved continuation."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/level_exchange.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_name("level_exchange_history.json").read_bytes())
    rows = data["periods"]
    results = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]["price"]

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

    note(.075, .95, "BHSM    /    LEVEL EXCHANGE                                       TRIPS 289 TO 432", 10, TEAL, "bold")
    note(.075, .894, "One level gains weight while mixing continues", 20, INK, "bold")
    note(.075, .847, "Both signs of free energy remain present. The strongest transfer is from +8.5 to +6.5.", 11, MUTED)
    note(.075, .783, "Share of the charged state at the end of each trip", 12.6, INK, "bold")
    def trip(rect):
        ax = axes(rect)
        ax.set(xlim=(288,432), xticks=np.arange(288,433,24))
        return ax

    ax = trip([.118, .607, .808, .132])
    amp = values("amplitudes")
    positive = np.sum(amp[:, :, np.array(data["levels"]) > 0]**2, axis=(1, 2))
    ax.plot(t, 100*positive, color=BLUE, lw=1.9)
    ax.plot(t, 100*values("ground"), color=TEAL, lw=1.8)
    ax.axhline(62.402, color=MUTED, ls=(0, (3, 2)), lw=1)
    ax.set(ylim=(59,89), yticks=[60,70,80])
    ax.text(291, 79.5, "All positive levels   84.91%", color=BLUE, weight="bold", fontsize=9.8)
    ax.text(390, 74.5, "+6.5 level   72.46%", color=TEAL, weight="bold", fontsize=9.8)
    ax.text(352, 63.8, "Above this line the +6.5 share protects the charge sign", color=MUTED, fontsize=9)
    note(.075, .538, "Charge contrast within each trip", 12.6, INK, "bold")
    note(.93, .538, "Shading spans the sample range", 10.3, MUTED, "normal", "right")
    ax = trip([.118, .379, .808, .123])
    low, mean, high, _ = values("contrast").T
    ax.fill_between(t, low, high, color="#b9ded6")
    ax.plot(t, mean, color=TEAL, lw=1.7)
    ax.axhline(0, color=INK, lw=.8)
    ax.set(ylim=(-.04,1.03), yticks=[0,.5,1])
    ax.text(291, .27, "The lowest sampled contrast is 0.609. Zero would mean equal charge in the two halves.",
            fontsize=9.6, color=MUTED)
    note(.075, .31, "Energy lost per trip", 12.6, INK, "bold")
    note(.93, .31, "Thousandths of one optical energy unit", 10.3, MUTED, "normal", "right")
    ax = trip([.118, .112, .808, .159])
    def total(key):
        return np.array([1000*sum(x[key] for x in row) for row in results["by_trip"]])

    ax.plot(t, 1000*(values("contact")+values("shear")), color=INK, lw=2.6, label="Actual loss")
    ax.plot(t, total("energy"), color="#c5722d", lw=1.5, ls=(0, (3, 2)), label="Periodic replay")
    ax.plot(t, total("floor"), color=RED, lw=1.9, label="Lower bound after retiming")
    ax.set(ylim=(0,6.8), yticks=[0,2,4,6])
    ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=9.6, labelcolor=INK,
              handlelength=1.7, columnspacing=1.8)
    ax.set_xlabel("Trip number", fontsize=9.5, color=MUTED, labelpad=6)
    note(.075, .022, "The bound applies to periodic replay with the measured interaction strengths. Actual loss includes earlier motion.", 9.8, MUTED)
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
