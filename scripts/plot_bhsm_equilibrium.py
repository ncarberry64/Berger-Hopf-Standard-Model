"""Charge protection, mixing and signed flux on the same optical time scale."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/equilibrium.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_name("motion_history.json").read_bytes())
    rows = data["periods"]+json.loads(OUTPUT.with_name("equilibrium_history.json").read_bytes())["cases"]["fine"]["periods"]
    results = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]["balance"]["paths"]["fine"]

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

    note(.075, .949, "BHSM    /    DYNAMIC EQUILIBRIUM                                    TRIPS 433 TO 1152", 10, TEAL, "bold")
    note(.075, .9, "Charge stays separated while energy still moves", 19, INK, "bold")
    note(.075, .853, "The dashed line marks the reconstruction after trip 864. Each point or bar averages 36 trips.", 11, MUTED)
    centers = t.reshape(-1, 36).mean(axis=1)

    def trip(rect, ylim, yticks):
        ax = axes(rect)
        ax.set(xlim=(432, 1152), xticks=np.arange(432, 1153, 144), ylim=ylim, yticks=yticks)
        ax.axvspan(864, 1152, color="#e9f2ee", zorder=-2)
        ax.axvline(864, color=MUTED, ls=(0, (3, 3)), lw=1.)
        return ax

    def group(x):
        return x.reshape(-1, 36).mean(axis=1)

    note(.075, .787, "Charge contrast and share of the +6.5 level", 12.6, INK, "bold")
    note(.925, .787, "Both shown as percentages", 10, MUTED, ha="right")
    ax = trip([.116, .6, .81, .154], (60, 92), [60, 70, 80, 90])
    for key, color in [("contrast", BLUE), ("ground_band", TEAL)]:
        y = 100*group(values(key)[:, 1])
        for section in [slice(12), slice(12, None)]:
            ax.plot(centers[section], y[section], "o-", markersize=4, color=color, lw=1.9)
    ax.axhline(62.5, color=MUTED, ls=(0, (4, 2)), lw=.95)
    ax.text(446, 87.2, "Charge contrast", color=BLUE, weight="bold", fontsize=9.8)
    ax.text(560, 71.8, "+6.5 share", color=TEAL, weight="bold", fontsize=9.8)
    ax.text(446, 64.9, "62.5% suffices for protection when the share stays above it throughout", color=MUTED, fontsize=9)
    note(.075, .533, "Energy mixed into the parent per trip", 12.6, INK, "bold")
    note(.925, .533, "Thousandths of an optical energy unit", 10, MUTED, ha="right")
    ax = trip([.116, .356, .81, .14], (0, 5), [0, 2, 4])
    lost = 1000*group(values("contact")+values("shear"))
    ax.bar(centers, lost, width=28, color="#bd6232")
    ax.text(884, 3.94, "Last 288 trips", color=INK, weight="bold", fontsize=10)
    ax.text(884, 3.04, "Every trip still contributes.", color=MUTED, fontsize=9.5)
    note(.075, .285, "Net energy sent to the parent per trip", 12.6, INK, "bold")
    note(.925, .285, "Same units, including changes in storage", 10, MUTED, ha="right")
    ax = trip([.116, .103, .81, .145], (-1.2, 5.3), [-1, 0, 2, 4])
    flows = 1000*group(values("net_to_parent"))
    ax.bar(centers, flows, width=28, color=np.where(flows < 0, TEAL, BLUE))
    ax.axhline(0., lw=.8, color=INK)
    count = results["ledger"]["returned_trips"]
    ax.text(884, 4.32, "The parent returned energy", color=TEAL, weight="bold", fontsize=9.5)
    ax.text(884, 3.35, "on %d of the last 288 trips." % count, color=TEAL, fontsize=9.5)
    ax.set_xlabel("Trip number", fontsize=9.5, color=MUTED, labelpad=6)
    note(.075, .022, "Negative bars show net return. A return can coincide with mixing when the parent draws on stored energy.", 9.6, MUTED)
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
