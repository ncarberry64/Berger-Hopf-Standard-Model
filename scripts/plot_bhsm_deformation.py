"""Show where the charge boundary bends and how its growth rate responds."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"deformation.png"
INK, MUTED, GRID = "#153449", "#456073", "#D6E0E4"
ORANGE, BLUE, TEAL, PURPLE = "#BA451B", "#2059B0", "#007461", "#754998"


def render():
    from matplotlib.colors import LinearSegmentedColormap
    data = json.loads((BASE/"deformation.json").read_bytes())["results"]
    row = data["scan"][-1]
    surface = row["geometry"]
    fig = plt.figure(figsize=(11.8, 6.45), facecolor="white")
    def label(x, y, txt, size=11, color=INK, weight="normal"):
        fig.text(x, y, txt, fontsize=size, color=color, weight=weight)
    label(.057, .916, "Where the parent bends and how the excitation responds", 18, weight="bold")
    label(.058, .855, "BHSM    /    Smooth charged state    /    Both angles and the moving charge boundary", 11, MUTED)
    label(.058, .762, "A    Bending of the charge boundary", 13, weight="bold")
    label(.537, .762, "B    Growth slows but remains positive", 13, weight="bold")
    label(.058, .711, "Second-order curvature on the two angular cycles", 10, MUTED)
    label(.537, .711, "Growth rate relative to the initial rate", 10, MUTED)
    left = fig.add_axes([.112, .324, .318, .335])
    right = fig.add_axes([.603, .324, .311, .335])
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=MUTED, labelsize=9)
    t = np.linspace(0., 2*np.pi, 301)
    coeffs = np.array(surface["curvature"])@[1, 1j]
    value = np.full((len(t), len(t)), coeffs[0].real)
    for (m, n), c in zip(surface["keys"][1:], coeffs[1:], strict=True):
        value += 2*(c*np.exp(1j*(m*t[None, :]+n*t[:, None]))).real
    cap = np.ceil(np.max(abs(value))*10)/10
    palette = LinearSegmentedColormap.from_list("bending", ["#135881", "#74BCCD", "#F8F8EF", "#FAC583", "#B24623"])
    field = left.imshow(value, origin="lower", extent=[0, 360, 0, 360], aspect="auto",
                        vmin=-cap, vmax=cap, cmap=palette)
    if value.min() < 0 < value.max():
        left.contour(t*180/np.pi, t*180/np.pi, value, levels=[0], colors=[INK], linewidths=.6)
    for axis in [left.xaxis, left.yaxis]:
        axis.set_ticks([0, 90, 180, 270, 360], labels=[str(k)+"°" for k in range(0, 361, 90)])
    left.set_xlabel("First angle", color=MUTED, labelpad=7)
    left.set_ylabel("Second angle", color=MUTED, labelpad=5)
    bar = fig.colorbar(field, cax=fig.add_axes([.138, .18, .265, .018]), orientation="horizontal")
    bar.set_ticks([-cap, 0, cap], labels=[f"−{cap:.1f}", "0", f"+{cap:.1f}"])
    bar.ax.tick_params(length=0, labelsize=9, colors=MUTED)
    bar.outline.set_visible(False)
    right.set_xlim(0, .0103)
    right.set_ylim(.40, 1.09)
    right.set_xticks([0, .0025, .005, .0075, .01], ["0", "0.0025", "0.005", "0.0075", "0.010"])
    right.set_yticks(np.arange(4, 11)*.1, [str(x*10)+"%" for x in range(4, 11)])
    right.set_xlabel("Charged amplitude per axis", color=MUTED, labelpad=7)
    right.grid(axis="y", color=GRID, linewidth=.7)
    a = np.linspace(0., .01, 200)
    for j, color, name, pos in [(1, BLUE, "Boundary", .548), (2, ORANGE, "Passing flow", .73)]:
        k = row["timing"]["rate"][j][1]
        rate = 1+k*a*a/data["frequency"][1]
        right.plot(a, rate, lw=2.4, color=color)
        right.plot(a[-1], rate[-1], "o", ms=5, color=color)
        right.annotate(f"{rate[-1]:.1%}", (a[-1], rate[-1]), xytext=(5, -3), textcoords="offset points",
                       color=color, fontsize=9.5, weight="bold")
        label(pos, .176, name, 10.5, color, "bold")
    label(.058, .07, "A shows the curvature coefficient per squared amplitude. B uses the cubic response at small amplitude.", 10, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=126, metadata={"Software": "BHSM"})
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
