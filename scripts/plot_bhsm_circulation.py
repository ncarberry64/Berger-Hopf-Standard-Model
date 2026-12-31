"""A moving charged state and inferred parent pressure."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/circulation.png"
INK, GRID, TEAL, BROWN, BLUE = "#162f43", "#dbe4ea", "#007769", "#b05121", "#355fa2"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_text(encoding="utf8"))
    results = data["results"]
    flow = results["streams"]
    y, rho, current, _, normal, phase, parent, _ = np.array(flow["samples"]).T
    fig = plt.figure(figsize=(10.4, 8.1), facecolor="white")
    fig.text(.104, .926, "Opposite charges can drive the same current", fontsize=19,
             color=INK, weight="bold")
    fig.text(.104, .876, "BHSM   /   Moving pair on linked paths   /   Stationary optical comparison",
             fontsize=11.5, color="#496377")
    top = fig.add_axes([.104, .563, .82, .217])
    bottom = fig.add_axes([.104, .18, .82, .215])
    for ax in (top, bottom):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors="#496377", labelsize=10)
        ax.grid(axis="y", color=GRID, lw=.75)
        ax.axhline(0, color="#8097a4", lw=.95)
        ax.axvline(.5, ls=(0, (2, 3)), color="#94a9b4", lw=1)
        ax.set(xlim=(0, 1), xticks=[0, .25, .5, .75, 1],
               xticklabels=["Return axis", "¼", "Middle cut", "¾", "Child axis"])
    top.set_title("Charge and current density", loc="left", color=INK, fontsize=12, pad=17, weight="bold")
    top.set(ylim=(-6.3, 6.4), yticks=[-6, -3, 0, 3, 6])
    top.plot(y, current, color=TEAL, lw=2.6)
    top.plot(y, rho, color=BROWN, lw=2.0, ls=(0,(4,2)))
    top.text(.155, 4.65, "Circulating current", color=TEAL, weight="bold")
    top.text(.155, -4.7, "Signed charge", color=BROWN, weight="bold")
    top.text(.555, -4.8, "96.87% of one charge unit\nin the child half", color=INK, va="bottom")
    bottom.set_title("How the parent balances pressure along the first angular direction",
                     loc="left", color=INK, fontsize=12, pad=17, weight="bold")
    bottom.set(ylim=(-36, 36), yticks=[-30, -15, 0, 15, 30])
    bottom.plot(y, phase, color=BLUE, lw=2.6)
    bottom.plot(y, parent-flow["pressure_scale"], color=BROWN, lw=2.6)
    bottom.text(.12, 20, "Moving pair and field", color=BLUE, weight="bold")
    bottom.text(.12, -25, "Parent change from baseline", color=BROWN, weight="bold")
    bottom.text(.61, .86, "Total stays near 473.74", color=INK, transform=bottom.transAxes)
    fig.text(.104, .068, "Horizontal position measures the fraction of optical volume. Densities and pressures use model units.",
             color="#496377", fontsize=10)
    fig.text(.104, .037, "The calculation infers the flow needed for balance. Formation and recovery remain open.",
             color="#496377", fontsize=10)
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
