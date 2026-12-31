"""Show the common route speed, the pressure mismatch and the radial cost test."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from fractions import Fraction
from scipy.special import eval_jacobi
from scipy.stats import beta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/seed_routes.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    fig = plt.figure(figsize=(11, 8.5), facecolor="#fafaf6")

    def label(x, y, txt, size=11, color=INK, weight="normal", align="left"):
        fig.text(x, y, txt, color=color, fontsize=size, weight=weight,
                 ha=align, va="center")

    def rule(y):
        fig.add_artist(plt.Line2D([.065, .935], [y, y], lw=.8, color="#ccd4d6"))

    label(.065, .948, "Can the same flow supply motion and pressure?", 20, weight="bold")
    label(.065, .904, "BHSM    /    One fixed gap, the saved particle modes and a common speed field", 12, MUTED)
    rule(.875)
    label(.065, .834, "A   /   The least costly speed", 13, weight="bold")
    y, phi = np.mgrid[0:1:301j, 0:2*np.pi:601j]
    speed = sum(2*float(Fraction(a))*np.cos(p*phi)*y**(p/2)*eval_jacobi((k-p)//2, 0, p, 2*y-1)
                for k, p, a in data["velocity"]["tones"])
    ax = fig.add_axes([.095, .57, .378, .214])
    lim = np.max(abs(speed))
    ax.imshow(speed, extent=(0, 360, 0, 1), origin="lower", cmap="RdBu", aspect="auto",
              vmin=-lim, vmax=lim)
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_yticks([0, .5, 1])
    ax.tick_params(colors=MUTED)
    ax.set_xlabel("Internal angle in degrees", color=MUTED)
    ax.set_ylabel("Internal coordinate", color=MUTED)
    label(.065, .469, "Blue raises the through share. Red lowers it.", 10.5, MUTED)
    label(.525, .834, "B   /   Which partners gain more?", 13, weight="bold")
    diff = data["velocity"]["pressure_difference"]
    shifts = [sum(float(Fraction(x)) for x in diff[s]) for s in ("UD", "NE")]
    label(.525, .781, "Upper minus lower, summed over each row", 10, MUTED)
    for i, (txt, values) in enumerate([("Flow contribution", shifts), ("Required at the round reference", [-40, 104])]):
        h = .735-.151*i
        label(.525, h, txt, 10.6, weight="bold")
        for j, val in enumerate(values):
            yy = h-.044-.041*j
            label(.525, yy, ["Quarks", "Leptons"][j], 10)
            length = .167*val/max(map(abs, values))
            fig.add_artist(plt.Line2D([.706, .706+length], [yy, yy],
                                       color=RED if val < 0 else TEAL, lw=8, solid_capstyle="butt"))
            label(.887, yy, f"{val:+.2f}" if not i else f"{val:+d}", 10, weight="bold")
        fig.add_artist(plt.Line2D([.706, .706], [h-.099, h-.03], lw=.8, color=INK))
    label(.525, .449, "Each pair uses its own scale. The signs disagree.", 10, MUTED)
    rule(.415)
    label(.065, .377, "C   /   How much split energy would it take at the start?", 13, weight="bold")
    r = data["pressure"]["radial_at_rest"]["round"]
    cap = data["distributed"]["forward_cap"]
    label(.065, .329, f"{cap:.2f}", 19, BLUE, "bold")
    label(.065, .291, "Maximum with both routes forward", 10, MUTED)
    label(.40, .329, "Above 54.10", 19, RED, "bold")
    label(.40, .291, "Required by the diagonal shifts", 10, MUTED)
    low, high = (float(Fraction(r[key])) for key in ("lower", "upper"))
    label(.70, .329, f"{low:.2f} to {high:.2f}", 19, TEAL, "bold")
    label(.70, .291, "Minimum if pressure is radial", 10, MUTED)
    label(.065, .223, "One radial example", 11, weight="bold")
    label(.065, .186, "Three narrow regions", 10, MUTED)
    label(.065, .155, "carry most of the load.", 10, MUTED)
    ax = fig.add_axes([.326, .144, .608, .105], facecolor="none")
    t = np.linspace(0., 1., 6000)
    density = sum(float(Fraction(a))*beta.pdf(t, i+1, r["degree"]-i+1)
                  for i, a in zip(r["indices"], r["weights"]))
    ax.fill_between(t, density/max(density), color=TEAL)
    ax.set(xlim=(0, 1), ylim=(0, 1.12), yticks=[])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_xlabel("Internal coordinate", color=MUTED, labelpad=2)
    label(.065, .041, "Dimensionless comparison with unit conversion. The physical pressure scale and the flow source remain open.",
          10.5, MUTED)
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
