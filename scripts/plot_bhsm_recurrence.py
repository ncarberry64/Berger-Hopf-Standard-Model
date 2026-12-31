"""Compare charge localization, the unresolved pressure and energy per return."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/recurrence.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_name("recurrence_history.json").read_bytes())
    rows = data["early"]["periods"]+data["late"]["periods"]

    def values(key):
        return np.array([row[key] for row in rows])

    t = values("turn")
    fig = plt.figure(figsize=(11, 9.1), facecolor="#fbfaf6")
    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.075, .95, "BHSM    /    RECURRENCE TEST                                    TRIPS 37 TO 288", 10, TEAL, "bold")
    note(.075, .895, "Charge separates while the flow keeps changing", 20, INK, "bold")
    note(.075, .847, "One evolving state, resumed after trip 36. Each point summarizes a full trip around the optical parent.", 10.9, MUTED)
    note(.075, .785, "Charge contrast between the two regions", 12.7, INK, "bold")
    ax = axes([.116, .56, .81, .18])
    def ticks(ax):
        ax.set(xlim=(36,288), xticks=[36,72,108,144,180,216,252,288])
    ticks(ax)
    low, mean, high, _ = values("contrast").T
    ax.fill_between(t, low, high, color="#c4e3db")
    ax.plot(t, mean, color=TEAL, lw=1.8)
    ax.plot(t, low, color=TEAL, lw=.85)
    ax.axhline(0, color=INK, lw=.9)
    ax.set(ylim=(-.22,1.05), yticks=[0,.25,.5,.75,1.])
    ax.annotate("Last sampled reversal", (59, -.03), (82, -.135), fontsize=9.5,
                arrowprops=dict(arrowstyle="-", color=RED), color=RED)
    ax.text(135, .80, "Mean", fontsize=10, color=TEAL, weight="bold")
    ax.text(203, .26, "Shading spans the lowest and\n highest values on each trip.",
            color=MUTED, fontsize=9.5, ha="center")
    note(.075, .482, "Tests for a repeating flow", 12.5, INK, "bold")
    note(.932, .482, "Both readings must reach zero", 10.4, MUTED, "normal", "right")
    ax = axes([.116, .317, .81, .137])
    ticks(ax)
    ax.plot(t, values("all_second"), color=BLUE, lw=2.2, label="Momentum oscillation")
    ax.plot(t, values("shear_two"), color=RED, lw=2, label="Shear pressure mismatch")
    ax.set(yticks=[0,2,4,6,8], ylim=(-.25,8.15))
    ax.legend(frameon=False, loc="upper right", ncol=2, fontsize=9.2, labelcolor=INK,
              handlelength=1.35, columnspacing=1.4)
    note(.075, .244, "Energy transferred out of ordered motion", 12.5, INK, "bold")
    ax = axes([.116, .105, .81, .111])
    ticks(ax)
    loss = values("contact")+values("shear")
    ax.plot(t, loss, lw=2.1, color=INK)
    ax.fill_between(t, 0, loss, color="#d9e4ed")
    ax.set(ylim=(-.0005,.028), yticks=[0,.01,.02])
    ax.set_xlabel("Trip number", fontsize=9.5, color=MUTED, labelpad=6)
    note(.075, .022, "The middle panel shows two components at twice the flight frequency. Values use the optical model's units.", 9.8, MUTED)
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
