"""Draw signed real projections of the archived scalar modes, plus interaction labels."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from scipy.special import eval_jacobi
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/seed_patterns.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def projection(k, j, z):
    q = k-2*j
    return np.real(z**q)*eval_jacobi(j, 0, q, 2*abs(z)**2-1)


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    fig = plt.figure(figsize=(11, 10.3), facecolor="#fafaf6")
    def label(x, y, text, fs=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=fs, color=color, weight=weight, ha=ha, va="center")
    def line(y):
        fig.add_artist(plt.Line2D([.055, .945], [y]*2, color="#ccd4d6", lw=.8))
    label(.055, .955, "Which patterns repeat across particle families?", 21, weight="bold")
    label(.055, .916, "BHSM   /   One possible view of the saved scalar modes. Each disk shows a field component.", 12, MUTED)
    label(.055, .868, "Matter   ·   spin ½", 12, weight="bold")
    for col, t in enumerate(["Shared mode", "Second slot", "Third slot"]):
        label(.335+.212*col, .868, t, 11.5, weight="bold")
    y, x = np.mgrid[-1:1:251j, -1:1:251j]
    z = x+1j*y
    cmap = LinearSegmentedColormap.from_list("two", ["#b54820", "#fffaf0", "#046667"])
    sectors = [("N", "Neutral leptons", "0", ["N₀", "N₁", "N₂"]),
               ("E", "Charged leptons", "−1", ["tau", "muon", "electron"]),
               ("U", "Up-type quarks", "+⅔", ["top", "charm", "up"]),
               ("D", "Down-type quarks", "−⅓", ["bottom", "strange", "down"])]
    for i, (s, title, charge, names) in enumerate(sectors):
        h = .778-.134*i
        line(h+.067)
        label(.055, h+.013, title, 13, weight="bold")
        label(.055, h-.016, "Charge   "+charge, 11.5, MUTED)
        for j, row in enumerate(data["modes"][s]):
            k, a, q = row["k"], row["j"], row["q"]
            left = .30+.212*j
            ax = fig.add_axes([left, h-.052, .097, .104])
            ax.set_axis_off()
            values = projection(k, a, z)
            im = ax.imshow(values, extent=(-1, 1, -1, 1), cmap=cmap, vmin=-1, vmax=1, origin="lower")
            rim = Circle((0, 0), 1, ec="#97acb4", fc="none", lw=.7)
            ax.add_patch(rim)
            im.set_clip_path(rim)
            label(left+.106, h+.017, names[j], 11.5, weight="bold")
            label(left+.106, h-.006, f"k, j   {k}, {a}", 10, MUTED)
            label(left+.106, h-.027, f"q      {q}", 10, MUTED)
    line(.309)
    label(.055, .284, "Teal is positive", 10.5, TEAL, "bold")
    label(.207, .284, "Rust is negative", 10.5, RED, "bold")
    label(.373, .284, "Pale lines mark zero. These signs describe phase, independent of electric charge.", 10, MUTED)
    label(.055, .256, "N₀, N₁ and N₂ are neutral slots. Assigning them to electron, muon or tau neutrinos requires a mixing calculation.", 10, MUTED)
    line(.232)
    label(.055, .205, "Bosons   /   What the interaction must do", 14, weight="bold")
    for j, (name, desc, spin) in enumerate([
            ("8 gluons", "Act on color", 1), ("W⁺, W⁻", "Exchange weak partners", 1),
            ("Photon, Z", "Two neutral directions", 1), ("Higgs", "Change scalar amplitude", 0)]):
        left = .055+.226*j
        label(left, .166, name, 12, TEAL, "bold")
        label(left, .139, desc, 10.5)
        label(left, .114, f"Spin {spin}", 10.5, MUTED)
    line(.09)
    label(.055, .059, "The common mode has four different charges. A physical seed model must also explain its environment.", 11, weight="bold")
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
