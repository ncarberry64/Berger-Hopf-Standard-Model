"""Render the reciprocal field and geometry response directly from the checked rows."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/axial_response.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    study = data["results"]["geometry"]
    records = study["projected"]["launches"]
    time = np.array(study["time_in_round_trips"])
    fig = plt.figure(figsize=(10.6, 7.0), facecolor="white")
    fig.text(.095, .928, "How the parent and the reversing field exchange energy",
             fontsize=17, color=INK, weight="bold")
    fig.text(.095, .878, "Two separate disturbances of equal energy, measured against the same prepared rotation",
             fontsize=11, color="#496377")
    for height, name, target, title, color in (
            (.535, "tilt", "common_axial", "Start with a tilt   /   Energy in the reversing electromagnetic field", TEAL),
            (.17, "axial", "geometry", "Start with a reversing field   /   Energy in the parent’s deformation", BLUE)):
        ax = fig.add_axes([.095, height, .83, .227])
        ax.set_title(title, fontsize=12, loc="left", color=INK, weight="bold", pad=11)
        ax.set_xlim(0, 2.01)
        ax.set_xticks(np.arange(9)/4)
        ax.set_ylim(0, .10)
        ax.set_yticks([0, .025, .05, .075, .1])
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=1))
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", labelsize=10, length=0, pad=7, colors=INK)
        ax.grid(True, axis="y", color=GRID)
        values = np.array(records[name]["traces"][target])
        ax.plot(time, values, color=color, lw=2.4)
        ax.fill_between(time, values, color=color, alpha=.105)
        idx = np.argmax(values)
        ax.scatter(time[idx], values[idx], s=40, color=color, ec="white", zorder=5)
        ax.annotate(f"{values[idx]:.1%}", (time[idx], values[idx]), xytext=(0, 9),
                    ha="center", textcoords="offset points", color=color, weight="bold", fontsize=10)
        ax.text(2.032, values[-1], f"{values[-1]:.1%}", va="center", color=color, fontsize=10, weight="bold")
    ax.set_xlabel("Time in middle-to-pole round trips", color=INK, fontsize=11, labelpad=8)
    fig.text(.095, .032, "Shares use the added energy as one unit. Energy can also pass to and from the prepared rotation.",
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
