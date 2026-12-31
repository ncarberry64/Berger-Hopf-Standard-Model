"""Render the charge and pressure profiles directly from the checked rows."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/depth_response.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    study = data["results"]["transport"]
    z = study["histories"]["shift_plus"]["samples_from_reference"]
    trips = study["times"]
    profiles = study["shift_profiles"]
    depth = profiles["depth_fraction"]
    fig = plt.figure(figsize=(10.6, 7.4), facecolor="white")
    fig.text(.09, .930, "Charge crosses the middle while pressure stays high",
             fontsize=18.5, color=INK, weight="bold")
    fig.text(.09, .885, "Changes from the prepared rotation after a direct charge displacement",
             fontsize=11.5, color="#496377")
    top = fig.add_axes([.09, .555, .86, .226])
    left = fig.add_axes([.09, .166, .392, .235])
    right = fig.add_axes([.555, .166, .395, .235])
    for ax in (top, left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", labelsize=10, length=0, pad=7, colors=INK)
        ax.grid(True, axis="y", color=GRID)
        ax.axhline(0., color="#9faeb9", lw=.9)
        if ax != top:
            ax.axvline(0., color="#9faeb9", ls=":", lw=1)
            ax.set_xticks([-1, 0, 1], ["North pole", "Middle", "South pole"])
            ax.set_xlim(-1, 1)
            ax.get_xticklabels()[0].set_ha("left")
            ax.get_xticklabels()[-1].set_ha("right")
    top.set_xlim(0, 2)
    top.set_ylim(-.026, .026)
    top.set_yticks([-.02, 0., .02])
    top.set_xticks(np.arange(9)/4)
    top.axvline(.5, color="#9faeb9", ls=":", lw=1.5)
    top.plot(trips, z["north"], color=TEAL, lw=2.5, label="Charge on the northern side")
    top.plot(trips, z["crossing"], color=BLUE, lw=2.5, label="Current crossing southward")
    top.legend(loc="lower center", bbox_to_anchor=(.5, 1.005), ncol=2, fontsize=11, frameon=False)
    top.set_xlabel("Elapsed time in middle-to-pole round trips", color=INK, fontsize=11, labelpad=7)
    left.set_title("Charge by depth", loc="left", fontsize=12, weight="bold", color=INK, pad=10)
    right.set_title("Radial pressure by depth  (× 10⁻³)", loc="left",
                    fontsize=12, weight="bold", color=INK, pad=10)
    for name, color, style, label in [
            ("launch", TEAL, "-", "Launch"), ("half", BROWN, "--", "Half a trip"),
            ("one", BLUE, ":", "One trip")]:
        left.plot(depth, profiles[name]["q"], color=color, lw=2.35, ls=style, label=label)
        right.plot(depth, np.array(profiles[name]["radial"])*1000, color=color, lw=2.35, ls=style)
    right.set_ylim(-.04, .83)
    right.set_yticks([0, .4, .8])
    left.set_yticks([-.1, 0, .1])
    handles, names = left.get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", bbox_to_anchor=(.51, .06),
               ncol=3, fontsize=10.8, frameon=False)
    fig.text(.09, .033, "The three pressure curves nearly coincide. Units use the fixed parent radius and the model charge.",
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
