"""Compare the two opposite phase arrangements and a previously separated pair."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/loop_charge.png"
INK, MUTED, TEAL, RED = "#152d42", "#425e70", "#006b72", "#b13e1a"


def render():
    study = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    new = study["releases"]["trials"]["equal_energy"]["trace"]
    saved = json.loads((OUTPUT.parent/"selection.json").read_bytes())
    old = saved["results"]["radial"]["strong"]["history"]
    fig = plt.figure(figsize=(10.6, 7.1), facecolor="white")
    fig.text(.093, .925, "Charge can separate and then return", fontsize=20,
             weight="bold", color=INK)
    fig.text(.093, .87, "BHSM   /   Net charge in the child half, in units of the positive elementary charge",
             fontsize=11.5, color=MUTED)
    top = fig.add_axes([.094, .461, .84, .292])
    bottom = fig.add_axes([.094, .179, .84, .145])
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10)
        ax.grid(axis="y", color="#d5dfe3", lw=.7)
        ax.set(xlim=(0, 2), xticks=[0, .5, 1, 1.5, 2])
    top.set(ylim=(-1.08, 1.08), yticks=[-1, -.5, 0, .5, 1], xticklabels=[])
    bottom.set(ylim=(-1.01, -.88), yticks=[-1, -.95, -.90],
               xticklabels=["Launch", "π/2", "π", "3π/2", "2π"])
    top.set_title("Initially balanced at every point", loc="left", fontsize=12.5,
                  weight="bold", color=INK, pad=14)
    top.axhline(0, color="#8ea2b0", lw=.8)
    x = new["time_over_pi"]
    y = np.array(new["contrast"])
    for sign, color, label in [(-1, TEAL, "Original"), (1, RED, "Conjugate")]:
        top.plot(x, sign*y, lw=2.1, color=color, label=label)
        top.scatter([.5, 1.5], sign*y[[64, 192]], s=25, color=color, zorder=4)
    top.legend(frameon=False, loc="lower right", ncol=2, bbox_to_anchor=(1.02, 1.016),
               labelcolor="linecolor")
    bottom.set_title("Already separated before a radial push", loc="left", fontsize=12.5,
                     weight="bold", color=INK, pad=14)
    bound = study["radial_inequalities"][0]["contrast_lower"]
    bottom.axhline(-bound, color=MUTED, lw=1.3, ls="--")
    bottom.text(1., -.919, "Continuous bound    −0.9023", fontsize=9.5, color=MUTED,
                ha="center")
    bottom.plot(old["time_over_pi"], -np.array(old["charge"]), lw=2.2, color=TEAL)
    bottom.set_xlabel("Optical time", color=MUTED, fontsize=10)
    fig.text(.094, .043, "The top curves are separate solutions at equal energy. The lower panel uses a closer scale and the saved radial test.",
             color=MUTED, fontsize=10)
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
