"""Charge on a round cap and an angular comparison at unchanged torus contrast."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/sm_surface.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.patches import Circle
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    flux, arc = data["flux"]["cases"]["fine"], data["arc"]
    d = np.zeros(1+max(flux["odd_degrees"]))
    d[flux["odd_degrees"]] = flux["source"]
    fig = plt.figure(figsize=(11, 8.2), facecolor="#fbfaf6")
    def note(x, y, msg, size, color=INK, weight="normal", ha="left"):
        fig.text(x, y, msg, ha=ha, va="center", color=color, fontsize=size, weight=weight)

    note(.07, .953, "BHSM     /     LOCAL CHARGE                                      TRIP 1152", 10, TEAL, "bold")
    note(.07, .90, "Where the charge sits matters", 21, INK, "bold")
    note(.07, .85, "The two patterns have the same charge contrast across the ring. A round region sees a different amount.", 11, MUTED)
    x = np.linspace(-1., 1., 463)
    y = x[:, None]**2+x**2
    mask = y <= 1
    y = np.minimum(y, 1.)
    rho = np.polynomial.legendre.legval(2*y-1, d)
    cmap = LinearSegmentedColormap.from_list("contrast", ["#0d355f", "#3783a4", "#faf5e6", "#e3884a", "#862515"])
    for i, k in enumerate([0, 8]):
        ax = fig.add_axes([.109+.441*i, .469, .329, .322])
        if k == 0:
            density = rho
        else:
            from math import comb
            base = .5*(2*y-1)
            norm = sum(comb(2*k, 2*j)*comb(2*j, j)*(base*base*y/4)**j for j in range(k+1))
            density = rho*(1+base*x)**(2*k)/norm
        ax.imshow(np.where(mask, np.arcsinh(density), np.nan), origin="lower",
                  extent=(-1,1,-1,1), cmap=cmap, vmin=-4.25, vmax=4.25)
        ax.add_patch(Circle((0.,0.), 1., fill=False, color=INK, lw=.9))
        ax.add_patch(Circle((0.,0.), np.sqrt(.5), fill=False, color=INK, ls=(0,(4,3)), lw=1.2))
        ax.plot([.5,.5], [-np.sqrt(.75),np.sqrt(.75)], color="white", lw=3.5)
        ax.plot([.5,.5], [-np.sqrt(.75),np.sqrt(.75)], color=INK, lw=1.45)
        ax.set_xlim(-1.02,1.02)
        ax.set_ylim(-1.02,1.02)
        ax.axis("off")
        mid=.2735+.441*i
        note(mid, .807, ["Saved pattern", "Imposed angular variation"][i], 12, INK, "bold", "center")
        note(mid, .446, "Charge right of the line    %.3f" % [arc["unmodified"][2],arc["trials"][3]["plus"][2]][i], 11, TEAL, "bold", "center")
    note(.07, .397, "Orange and blue show opposite signs on the same compressed scale. The dashed circle marks the torus cut.", 10, MUTED)
    note(.07, .365, "The vertical line bounds a 60° ball on the optical hypersphere, projected onto the first complex coordinate.", 10, MUTED)
    ax = fig.add_axes([.113,.137,.795,.165], facecolor="none")
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#d5dcdc",lw=.7)
    ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
    loc = np.arange(4)
    ax.set(xlim=(-.5,3.5), ylim=(0,1.14), xticks=loc, xticklabels=[str(v)+"°" for v in arc["degrees"]],yticks=[0,.3,.6,.9])
    ax.bar(loc-.17,arc["unmodified"],width=.32,color=BLUE)
    ax.bar(loc+.17,arc["trials"][3]["plus"],width=.32,color=TEAL)
    ax.axhline(arc["target"], color=MUTED, ls=(0,(3,3)), lw=1)
    ax.text(-.44,.983,"Torus contrast 0.893 in both cases", fontsize=9.5, color=MUTED)
    ax.text(1.79,.983,"Saved", fontsize=9.5, weight="bold", color=BLUE)
    ax.text(2.38,.983,"Imposed", fontsize=9.5, weight="bold", color=TEAL)
    note(.51, .076,"Angular radius of the ball", 10, INK, ha="center")
    note(.07,.032,"The imposed variation preserves winding. It tests a possible redistribution, with no claim of spontaneous formation.",9.5, MUTED)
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
