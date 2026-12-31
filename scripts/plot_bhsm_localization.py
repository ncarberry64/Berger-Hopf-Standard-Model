"""Local charge contrast and axial spin transfer."""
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
OUTPUT = ROOT/"artifacts/systems/localization.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    motion = results["motion"]
    t = np.array(motion["sample_tau_over_pi"])
    runs = motion["runs"]
    a, b = (runs[k]["resolved"]["series"] for k in ("together", "apart"))
    fig = plt.figure(figsize=(10.6, 7.5), facecolor="white")
    fig.text(.102, .925, "Opposite charges mix and gather again across the surface",
             fontsize=17, color=INK, weight="bold")
    fig.text(.102, .872, "BHSM   /   Fixed depth profile and material   /   Evolving electric potential   /   Angular degree 10",
             fontsize=10.8, color="#496377")
    top, bottom = [fig.add_axes([.102, y, .838, .232]) for y in (.533, .167)]
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", length=0, pad=6, colors="#496377")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=GRID, lw=.75)
        ax.set(xlim=(0, 1), xticks=[0, .25, .5, .75, 1.])
    top.set_title("Largest net charge any region can enclose", loc="left", pad=14,
                  color=INK, weight="bold", fontsize=12)
    top.set(yticks=[0, .25, .5, .75, 1], ylim=(-.04, 1.05), xticklabels=[])
    top.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    top.plot(t, b["tv"], color=TEAL, lw=2.3)
    top.plot(t, a["tv"], color=BROWN, lw=2.1)
    top.scatter(.5, b["tv"][16], s=35, color=TEAL, zorder=3)
    top.text(.5, .72, "Started apart", color=TEAL, ha="center", weight="bold")
    top.text(.5, .58, "45.3% at midpoint", color=TEAL, ha="center")
    top.text(.5, .14, "Started together    /    sampled peak 2.36%", color=BROWN, ha="center")
    bottom.set_title("Axial angular momentum of the added state", loc="left", pad=14,
                     color=INK, weight="bold", fontsize=12)
    bottom.text(1, 1.12, "Started apart", transform=bottom.transAxes, color="#496377", ha="right")
    spin = np.array(b["added_spin"])
    orbit = np.array(b["added_orbit"])
    bottom.plot(t, -spin, color=BLUE, lw=2., label="Spin")
    bottom.plot(t, -orbit, color=BROWN, lw=2., label="Orbital")
    bottom.plot(t, -spin-orbit, color=INK, lw=1.7, ls="--", label="Sum")
    bottom.set(ylim=(-.02, .55), yticks=[0, .25, .5],
               xticklabels=["0", "π/4", "π/2", "3π/4", "π"])
    bottom.legend(ncol=3, frameon=False, fontsize=10, loc="lower center")
    bottom.set_xlabel("Elapsed proper time divided by the reference radius", labelpad=7, color=INK)
    fig.text(.102, .038, "Both angular components are shown along the initial spin direction. The whole parent stays electrically neutral.",
             fontsize=9.8, color="#496377")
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
