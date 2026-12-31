"""Charge separation, overlap with circulation and returning parent energy."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/radial_induction.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]["trials"]
    old = data["unchanged"]
    trace = old["trace"]
    t = np.array(trace["cycles"])
    fig = plt.figure(figsize=(10.4, 8.3), facecolor="white")
    fig.text(.105, .935, "The parent transfers part of the pattern, then takes it back",
             fontsize=16.3, weight="bold", color=INK)
    fig.text(.105, .89, "BHSM    /    Eight optical cycles with the original parent flow and no imposed drive",
             fontsize=11.3, color=MUTED)
    panels = [fig.add_axes([.105, y, .84, h]) for y, h in ((.675, .13), (.405, .167), (.162, .14))]
    for i, ax in enumerate(panels):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=10)
        ax.set(xlim=(0, 8), xticks=np.arange(9))
        ax.grid(color="#d9e3eb", lw=.65)
        if i < 2:
            ax.tick_params(labelbottom=False)
    top, mid, bot = panels
    def title(ax, s):
        ax.set_title(s, loc="left", pad=13, fontsize=11.8, weight="bold", color=INK)
    title(top, "Excess of the added charge over its compensation in the child half")
    top.set(ylim=(-.46, 1.08), yticks=[0, .5, 1])
    top.plot(t, trace["charge"], color=BLUE, lw=1.4)
    top.axhline(0, color="#95aabb", lw=.7)
    title(mid, "Share of the wave in the stationary circulating pattern")
    mid.set(ylim=(.061, .085), yticks=[.065, .07, .075, .08, .085])
    mid.yaxis.set_major_formatter(PercentFormatter(1., decimals=1))
    mid.plot(t, trace["weights"], color=TEAL, lw=1.3)
    mid.scatter(np.arange(9), old["cycle_weights"], color=TEAL, s=24, zorder=3)
    mid.axhline(old["cycle_weights"][0], color=MUTED, ls="--", lw=.8)
    mid.text(.24, .0813, "8.29% peak", fontsize=10.5, weight="bold", color=TEAL)
    mid.text(6.5, .0722, "6.68% at end", fontsize=10.5, weight="bold", color=TEAL)
    title(bot, "Energy in the disturbance of the parent flow")
    bot.plot(t, trace["ray_energy"], color=RED, lw=1.45)
    bot.set(ylim=(-.012, .25), yticks=[0, .1, .2])
    bot.scatter(np.arange(9), old["cycle_ray_energy"], color=RED, s=24, zorder=3)
    bot.set_xlabel("Optical cycles", color=MUTED, labelpad=6, fontsize=10)
    fig.text(.105, .047, "Dots mark completed cycles. The dashed line is the initial share. Energy is in the optical model’s units.",
             color=MUTED, fontsize=10)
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
