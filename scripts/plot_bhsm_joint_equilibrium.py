"""Display equilibria and relative motion in the first growing bend."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"joint_equilibrium.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    data = json.loads((BASE/"joint_equilibrium.json").read_bytes())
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

    label(.054, .94, "Can a balanced surface recover from a bend?", 20, bold=True)
    label(.054, .883, "BHSM    /    Charged pair, reflecting paths and a responding parent    /    Linear comparison", 10.8, MUTED)
    label(.054, .806, "A    The parent changes shape", 13, bold=True)
    label(.054, .756, "Local scale relative to the mean at rest", 10, MUTED)
    label(.54, .806, "B    Charge and contact move apart", 13, bold=True)
    label(.54, .756, "Amplitude of their separation relative to its initial value", 10, MUTED)
    a = axes([.108, .31, .355, .385])
    y = np.linspace(0., 1., 801)
    a.axvline(.5, color=MUTED, lw=.9, ls=":")
    a.axhline(0., color=MUTED, lw=.9)
    for row, color in zip(r["stationary"]["cases"][1:], [BLUE, TEAL], strict=True):
        scale = np.polynomial.chebyshev.Chebyshev(row["coefficients"]["half_scale"], domain=[.5, 1.])
        a.plot(y, 100*(scale(np.maximum(y, 1-y))-1.), lw=2.4, color=color)
    a.set_xlim(0., 1.)
    a.set_ylim(-2., 2.)
    a.set_yticks([-2., -1., 0., 1., 2.], ["−2%", "−1%", "0%", "+1%", "+2%"])
    a.set_xticks([0., .5, 1.], ["Axis", "Contact", "Axis"])
    a.set_xlabel("Position in normalized volume", color=MUTED, labelpad=8)
    b = axes([.587, .31, .354, .385])
    t = np.linspace(0., 6., 241)
    for row, color in zip(r["bend"]["cases"], [ORANGE, PURPLE], strict=True):
        last = row["scan"][-1]
        d = np.linalg.norm(last["separation"])
        amplitude = d*np.exp(t*last["growth"])
        b.plot(t, amplitude/d, lw=2.4, color=color)
    b.set_xlim(0., 6.)
    b.set_ylim(.94, 2.78)
    b.set_yticks([1., 1.5, 2., 2.5], ["1×", "1.5×", "2×", "2.5×"])
    b.set_xlabel("Optical time", color=MUTED, labelpad=8)
    label(.11, .188, "Setting 4", 10.5, BLUE, True)
    label(.308, .188, "Setting 16", 10.5, TEAL, True)
    label(.587, .188, "Flow 3", 10.5, ORANGE, True)
    label(.795, .188, "Flow 4", 10.5, PURPLE, True)
    label(.054, .111, "The change in slope carries the surface stress.", 10.1, INK, True)
    label(.054, .063, "Both settings admit positive flow on each side.", 9.8, MUTED)
    label(.54, .111, "Both flows support the same resting shape at setting 4.", 10.1, INK, True)
    label(.54, .063, "Curves show the growing envelope of a small oscillation.", 9.8, MUTED)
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
