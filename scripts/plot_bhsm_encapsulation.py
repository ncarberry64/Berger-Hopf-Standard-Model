"""Compare size memory and motion relative to the charge marker."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"encapsulation.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"encapsulation.json").read_bytes())
    r = data["results"]
    fig = plt.figure(figsize=(11.4, 7.3), facecolor="white")

    def label(x, y, msg, size=10, color=INK, bold=False):
        fig.text(x, y, msg, va="center", fontsize=size, color=color, weight="bold" if bold else "normal")

    def axes(box):
        ax = fig.add_axes(box)
        ax.grid(axis="y", color=GRID, lw=.7)
        ax.set_axisbelow(True)
        for line in ax.spines.values():
            line.set_visible(False)
        ax.tick_params(length=0, labelsize=9, colors=MUTED, pad=5)
        return ax

    label(.053, .94, "What would have to return to equilibrium?", 20, bold=True)
    label(.054, .887, "BHSM    /    Two tests of a disturbed surface    /    Pressure settings are in optical model units.", 10.8, MUTED)
    label(.054, .81, "A    Does the size return?", 13, bold=True)
    label(.054, .758, "Uniform incoming flow after a unit displacement", 10, MUTED)
    label(.54, .81, "B    Does the charge follow the bend?", 13, bold=True)
    label(.54, .758, "Growing motions in the charged comparison", 10, MUTED)
    a = axes([.087, .30, .382, .405])
    a.axhline(0., color=INK, lw=1.5)
    a.axhline(1., color=MUTED, lw=1., ls=":")
    t = np.linspace(0., 12., 401)
    for row, color in zip(r["size"]["cases"][1:], [BLUE, ORANGE], strict=True):
        series = row["mean_size"]+row["persistent_cosine"]*np.cos(t*row["angular_frequency"])
        a.plot(t, series, lw=2.1, color=color)
    a.set_xlim(0, 12)
    a.set_ylim(-.06, 2.4)
    a.set_yticks([0, .5, 1, 1.5, 2.])
    a.set_xlabel("Optical time in the persistent oscillation", color=MUTED, labelpad=9)
    b = axes([.596, .30, .335, .405])
    b.set_xscale("log")
    b.set_xlim(5.e-5, 2.)
    b.set_ylim(.35, 3.7)
    b.set_yticks([1, 2, 3], ["4", "2", "1"])
    b.set_ylabel("Spatial profiles retained", color=MUTED, labelpad=8)
    b.set_xticks([.0001, .001, .01, .1, 1.], ["0.01%", "0.1%", "1%", "10%", "100%"])
    b.set_xlabel("Charge marker motion / surface motion", color=MUTED, labelpad=9)
    b.axvline(1., color=INK, lw=1.3)
    for row in r["contact"]["cases"]:
        y = 3-np.log2(row["profiles"])
        low = row["intensity_per_tension"] == 4
        pos = y+(.135 if low else -.135)
        x = np.linalg.norm(row["neutral_displacement"])
        color = BLUE if low else ORANGE
        b.plot(x, pos, "o", color=color, markersize=7)
        b.text(x*1.42, pos, f"{100*x:.3f}%", fontsize=9, va="center", color=color)
    b.text(.73, 3.5, "Equal motion", ha="right", va="center", color=INK, fontsize=9)
    label(.078, .178, "Pressure setting 4", 10.2, BLUE, True)
    label(.271, .178, "Pressure setting 16", 10.2, ORANGE, True)
    label(.054, .104, "Zero size error is the target. Both oscillations persist.", 10.1, INK, True)
    label(.054, .058, "Only the long-term component is shown.", 9.7, MUTED)
    label(.54, .104, "The charge marker moves less than 0.4% as far.", 10.1, INK, True)
    label(.54, .058, "The results depend on the spatial approximation.", 9.7, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=120, metadata={"Software": "BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    blob = render()
    if render() != blob:
        raise SystemExit("Inconsistent rendering")
    if args.write:
        OUT.write_bytes(blob)
    if blob != OUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUT.name)
