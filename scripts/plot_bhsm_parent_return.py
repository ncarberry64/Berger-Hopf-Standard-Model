"""Render the paired pressure and energy transfer directly from the checked rows."""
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
OUTPUT = ROOT/"artifacts/systems/parent_return.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    case = data["results"]["contact"]["pulses"]["out"]
    record = case["profile"]
    t = np.asarray(record["time"])
    cycles = t*2/t[-1]
    fig = plt.figure(figsize=(10, 6.55), facecolor="white")
    fig.text(.10, .925, "Energy travels into the parent and back",
             fontsize=20, color=INK, weight="bold")
    fig.text(.10, .876, "Opposite impulses of equal energy  /  fixed geometry  /  32 depth modes",
             fontsize=11.5, color="#496377")
    ax = fig.add_axes([.10, .493, .86, .30])
    bottom = fig.add_axes([.10, .15, .86, .248])
    for panel in (ax, bottom):
        panel.set_xlim(0, 2)
        panel.set_xticks(np.arange(9)/4)
        panel.set_ylim(-.04 if panel == ax else -.39, 1.045)
        panel.set_yticks([0., .5, 1.])
        panel.spines[:].set_visible(False)
        panel.tick_params(axis="both", labelsize=10, length=0, pad=7, colors=INK)
        panel.grid(True, axis="y", color=GRID)
        panel.axvline(1., color="#9faeb9", ls=":", lw=1.3)
        panel.axhline(0., color="#9faeb9", lw=.9)
    ax.tick_params(labelbottom=False)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.plot(cycles, record["export"], color=TEAL, lw=2.5, label="Net energy sent outward")
    ax.fill_between(cycles, record["export"], color=TEAL, alpha=.09)
    ax.plot(cycles, record["error"], color=BLUE, lw=2.4, label="Field rotation error remaining")
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.00), ncol=2, fontsize=11, frameon=False)
    for i, value, offset in ((24, "78%", (-5, -32)), (60, "7%", (-3, 20))):
        ax.scatter(cycles[i], record["export"][i], s=48, color=TEAL, ec="white", zorder=5)
        ax.annotate(value, (cycles[i], record["export"][i]), xytext=offset,
                    ha="center", textcoords="offset points", color=TEAL, weight="bold", fontsize=11)
    bottom.set_title("Change in radial pressure inside the contact region", color=INK, fontsize=12,
                     loc="left", pad=11, weight="bold")
    bottom.plot(cycles, record["pressure"], color=BROWN, lw=2.4)
    bottom.fill_between(cycles, record["pressure"], color=BROWN, alpha=.08)
    bottom.set_xlabel("Elapsed time in surface-to-pole round trips", labelpad=7, fontsize=11, color=INK)
    fig.text(.10, .022, "Energy and integrated pressure use the added energy as one unit. Error is relative to its initial value.",
             fontsize=9.6, color="#496377")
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
