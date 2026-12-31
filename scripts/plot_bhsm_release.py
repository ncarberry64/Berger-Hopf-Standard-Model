"""Surface opening and subsequent optical transport in two separate comparisons."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/release.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    front = data["front"]
    wave = data["propagation"]
    total = data["packet"]["ledger"]["energy"]
    fig = plt.figure(figsize=(10.6, 8.6), facecolor="white")
    fig.text(.105, .936, "Where does the energy go after contact opens?",
             fontsize=17.4, weight="bold", color=INK)
    fig.text(.105, .896, "BHSM    /    Two separate calculations with different clocks and energy scales",
             fontsize=11.3, color=MUTED)
    top, bottom = [fig.add_axes([.105, y, .815, .202]) for y in (.585, .175)]
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=MUTED, labelsize=10)
        ax.set(ylim=(-.02, 1.03), yticks=[0, .25, .5, .75, 1],
               yticklabels=["0", "25%", "50%", "75%", "100%"])
        ax.grid(axis="y", color="#dce5eb", lw=.8)
        ax.set_axisbelow(True)
    fig.text(.105, .834, "1    Surface energy still inside the original opening", color=INK,
             fontsize=13, weight="bold")
    t = np.array(front["time"])/front["half_length"]
    top.set(xlim=(0, 1.25), xticks=np.arange(6)/4)
    top.axvline(front["cone_hits_cut"]/front["half_length"], color=MUTED, ls=":", lw=1.3)
    for key, color, lw in [("through", BLUE, 3.5), ("open", RED, 2.1)]:
        top.plot(t, np.array(front["energy"][key])/front["at_pinch"][0],
                 color=color, lw=lw, ls="--" if key == "open" else "-")
    top.text(.07, .44, "Same until the disturbance\nreaches the measuring edge", color=MUTED, fontsize=10)
    top.text(.937, .49, "Stays connected", color=BLUE, fontsize=10.5, weight="bold")
    top.text(1.015, .102, "Free edges", color=RED, fontsize=10.5, weight="bold")
    top.set_xlabel("Time after the pinch divided by the tip exit time", color=MUTED, labelpad=5)
    fig.text(.105, .481, "Both curves track surface motion. Opening alone transfers zero work into the field.",
             fontsize=10.4, color=INK)
    fig.text(.105, .421, "2    Electromagnetic wave energy in the other half of the parent",
             fontsize=13, color=INK, weight="bold")
    x = np.array(wave["time_over_pi"])
    low, mid, high = np.array(wave["outside_low_mid_high"]).T/total
    bottom.set(xlim=(0., 1.), xticks=[0, .25, .5, .75, 1.])
    bottom.fill_between(x, low, high, color="#addecf")
    bottom.plot(x, mid, color=TEAL, lw=2.6)
    bottom.text(.5, .55, "Over 97% crosses", ha="center", color=TEAL, weight="bold", fontsize=11)
    bottom.text(.5, .39, "The wave returns on the closed surface", ha="center", color=MUTED, fontsize=10)
    bottom.set_xlabel("Time since the prescribed wave launch in units of the recurrence time", color=MUTED,
                      labelpad=5)
    fig.text(.105, .062, "The band allows for omitted modes. The collision has yet to supply this wave’s current.",
             fontsize=10.4, color=INK)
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
