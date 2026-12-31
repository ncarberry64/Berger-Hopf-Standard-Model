"""Illustrate the conditional mode selector and minimum connected profile."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/seed_minimum.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    old = json.loads((OUTPUT.parent/"seed_patterns.json").read_bytes())["results"]["modes"]
    fig = plt.figure(figsize=(11, 8.8), facecolor="#fbfbf7")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 11), ylim=(0, 8.8))
    ax.set_axis_off()

    def label(x, y, txt, size=11, col=INK, weight="normal", ha="left"):
        ax.text(x, y, txt, color=col, fontsize=size, ha=ha, va="center", weight=weight)

    def rule(y):
        ax.plot([.55, 10.45], [y]*2, color="#c5d2d4", lw=.9)
    label(.55, 8.36, "How one wave can connect four matter sectors", 20, weight="bold")
    label(.55, 7.95, "BHSM    /    A minimum in the saved scalar model. Each circle is an internal mode (k, j).", 12, MUTED)
    rule(7.63)
    for x, txt in [(.55, "Matter"), (3.35, "Shared"), (5.9, "Second"), (8.45, "Third")]:
        label(x, 7.34, txt, 11, MUTED, "bold", "left" if x < 1 else "center")
    rows = [("N", "Neutral leptons", ("N₀", "N₁", "N₂")), ("E", "Charged leptons", ("tau", "muon", "electron")),
            ("U", "Up-type quarks", ("top", "charm", "up")), ("D", "Down-type quarks", ("bottom", "strange", "down"))]
    xs = [3.35, 5.9, 8.45]
    colors = ["#91451f", "#255da0", "#6b4d87", "#ac324f", TEAL]
    tones = data["pulse"]["profile"]
    for i, (s, family, names) in enumerate(rows):
        y = 6.64-i*1.13
        label(.55, y, family, 12.5, weight="bold")
        for a, b in data["pulse"]["sectors"][s]["squared_edges"]:
            a, b = int(a), int(b)
            k = old[s][b]
            tone = [k["k"], k["q"]] if not a else ([8, 4] if s == "D" else [4, 2])
            color = colors[tones.index(tone)]
            if b-a == 2:
                t = np.linspace(0, 1, 151)
                ax.plot(xs[a]+(xs[b]-xs[a])*t, y+1.84*t*(1-t), color=color, lw=2.3)
            else:
                ax.plot([xs[a], xs[b]], [y]*2, color=color, lw=2.3)
        for x, r, name in zip(xs, old[s], names):
            ax.add_patch(Circle((x, y), .255, ec=INK, fc="#f2f4ef", lw=1.1, zorder=3))
            label(x, y, f'{r["k"]}, {r["j"]}', 10, INK, "bold", "center")
            label(x, y-.412, name, 10, MUTED, ha="center")
    rule(2.55)
    label(.55, 2.27, "Five wave components", 12, weight="bold")
    for i, (color, (k, q)) in enumerate(zip(colors, tones)):
        x = 3.34+1.434*i
        ax.plot([x, x+.31], [2.27]*2, color=color, lw=3)
        label(x+.4, 2.27, f"({k}, {q})", 11, color, "bold")
    label(.55, 1.92, "Line colors give the wave degree and absolute winding. Blue links the two excited modes in three rows.", 10.5, MUTED)
    label(.55, 1.66, "The down row uses the same teal component twice. Neutral modes have no assigned flavor order.", 10.5, MUTED)
    rule(1.36)
    label(.55, 1.05, "Why the environment must distinguish the two weak partners", 13.3, weight="bold")
    label(.55, .71, "The up quark needs (10, 1). The same mode would add an unwanted fourth state to the down row.", 11)
    label(.55, .43, "Using the upper or lower weak position can separate them. The physical selection mechanism is open.", 11)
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
