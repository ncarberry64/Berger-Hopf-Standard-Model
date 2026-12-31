"""The local surface during equal-energy collisions."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/capture_collision.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    case = json.loads((OUTPUT.parent/"capture.json").read_bytes())["results"]["collision"]
    x = np.array(case["time_to_contact"])
    t = -x[::-1]
    y = np.array(case["central_area_opposing"])[::-1]
    fig = plt.figure(figsize=(10.6, 6.6), facecolor="white")
    fig.text(.09, .91, "The direction of impact changes what reaches the center",
             fontsize=16.2, weight="bold", color=INK)
    fig.text(.09, .853, "Equal incoming energy and zero total momentum in both trials   /   BHSM regular interface",
             fontsize=11.1, color=MUTED)
    left = fig.add_axes([.09, .255, .385, .435])
    right = fig.add_axes([.57, .255, .385, .435])
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10)
        ax.grid(color="#dae4eb", lw=.7)
    left.set_title("Surface element at the center", loc="left", pad=16, fontsize=12, weight="bold", color=INK)
    left.plot(t, case["central_area_matched"][::-1], color=TEAL, lw=2.5)
    left.plot(t, y, color=RED, lw=2.5)
    left.set(ylim=(-.03, 1.08), xlim=(-1, 0), yticks=[0,.25,.5,.75,1],
             xticks=[-1,-.75,-.5,-.25,0])
    left.set_xlabel("Time relative to contact, in pulse lengths", fontsize=10, color=MUTED, labelpad=10)
    left.text(-.54, .89, "Matching bends", color=TEAL, fontsize=10, weight="bold")
    left.text(-.97, .28, "Opposing bends", color=RED, fontsize=10, weight="bold")
    left.scatter([0],[0],color=RED,zorder=5,s=42,clip_on=False)
    right.set_title("The central strip at first contact", loc="left", pad=16, fontsize=12, weight="bold", color=INK)
    s = np.linspace(-1, 1, 1401)
    angle = np.pi/2*(1-s*s)**3
    def integral(v):
        p = np.r_[0, np.cumsum(v[:-1]+v[1:])]/(len(s)-1)
        return p-p[len(s)//2]
    xcoord, zcoord = integral(np.cos(angle)), integral(np.sin(angle))
    right.plot(xcoord, zcoord, lw=2.5, color=TEAL)
    right.plot(xcoord, 0*s, lw=2.5, color=RED)
    right.scatter([0],[0],color=RED,zorder=5,s=42)
    right.annotate("Pinch", xy=(0,0), xytext=(.25,-.27), color=RED, weight="bold", fontsize=10.3,
                   arrowprops={"arrowstyle":"->","color":RED})
    right.set(xlim=(-.72,.72), ylim=(-.64,.64), xticks=[-.6,0,.6], yticks=[-.5,0,.5])
    right.set_xlabel("Position along the original surface", fontsize=10, color=MUTED, labelpad=10)
    fig.text(.09,.103, "The opposing bends concentrate a finite strip into a small region. The point itself carries no finite energy.",
             color=INK, weight="bold", fontsize=10.25)
    fig.text(.09,.057, "The calculation stops at the first pinch. Seed breakage and what leaves the surface still require a transfer law.",
             color=MUTED, fontsize=10.15)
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
