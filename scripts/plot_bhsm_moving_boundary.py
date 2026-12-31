"""Plot torque balance, recovery and excess energy in the open comparison."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/moving_boundary.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    drag = data["drag"]
    recovery = data["response"]["recovery"]
    tr = recovery["trace"]
    fig = plt.figure(figsize=(11, 8.5), facecolor="#fbfaf6")

    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.07, .95, "BHSM     /     MOVING BOUNDARY                                    OPEN FLOW COMPARISON", 10, TEAL, "bold")
    note(.07, .89, "Can the flow restore a reversed differential?", 21, INK, "bold")
    note(.07, .84, "The moving face reaches zero net torque. Its opposite local reactions leave a measurable current difference.", 11, MUTED)
    note(.07, .777, "Local current difference relative to its steady value", 13, INK, "bold")
    ax = axes([.105, .477, .825, .262])
    t = tr["time_over_pi"]
    ax.axhspan(-1.1, 0, color="#f4e9df")
    ax.axhline(0, lw=.9, color=MUTED)
    ax.axhline(1, lw=.9, color=TEAL, ls=":")
    off, = ax.plot(t, tr["undamped"], color="#ad826e", lw=1.25, ls="--", label="Loss removed")
    rev, = ax.plot(t, tr["reversed"], color=TEAL, lw=2.6, label="Flow after reversal")
    fill, = ax.plot(t, tr["filling"], color=BLUE, lw=1.9, label="Flow from zero")
    ax.set(xlim=(0, 8), ylim=(-1.13, 3.01), yticks=range(-1, 4), xticks=range(9))
    ax.set_xlabel("Elapsed time in undisturbed radial returns", color=MUTED, fontsize=10, labelpad=6)
    ax.legend(handles=[rev, fill, off], ncol=3, loc="upper center", bbox_to_anchor=(.5, -.21),
              frameon=False, fontsize=10, labelcolor=INK, handlelength=3)
    note(.07, .33, "Opposing torque across the face", 12.5, INK, "bold")
    ax = axes([.107, .154, .339, .14])
    y, force = np.array(drag["y"]), np.array(drag["torque"])
    ax.plot(y, force, lw=1.5, color=INK)
    ax.fill_between(y, force, where=force>=0, interpolate=True, color=TEAL, alpha=.68)
    ax.fill_between(y, force, where=force<=0, interpolate=True, color=RED, alpha=.62)
    ax.axhline(0, color=MUTED, lw=.8)
    ax.set(xlim=(0, 1), ylim=(-8.65, 2.6), yticks=[-8, -4, 0, 2], xticks=[0, .25, .5, .75, 1])
    ax.set_xlabel("Surface coordinate y", fontsize=10, color=MUTED, labelpad=5)
    note(.54, .33, "Disturbance energy remaining", 12.5, INK, "bold")
    ax = axes([.592, .154, .337, .14])
    ax.semilogy(t, tr["relative_energy"], color=TEAL, lw=2.25)
    ax.axhline(.25, color=RED, ls="--", lw=1.1)
    ax.text(4.5, .026, "Sign threshold at ¼", fontsize=9, color=RED, ha="center")
    ax.set(xlim=(0, 8), ylim=(1.e-7, 2.), xticks=range(0,9,2), yticks=[1., .001, 1.e-6])
    ax.set_xlabel("Elapsed radial returns", fontsize=10, color=MUTED, labelpad=5)
    note(.07, .045, "Projected flow with weak reflection and fresh paths. Removing the loss term is an oscillator control only.", 10.5, MUTED)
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
