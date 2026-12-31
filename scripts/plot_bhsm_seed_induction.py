"""Plot the launch, stability test and pressure budget from the induction record."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/seed_induction.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    f = data["forward"]
    trace, orbit = f["trace"], f["relative_equilibrium"][-1]
    fig = plt.figure(figsize=(11, 8.1), facecolor="#fbfaf6")

    def text(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.grid(axis="x", color="#d8dfe0", linewidth=.8)
        ax.set_axisbelow(True)
        return ax

    text(.065, .95, "BHSM    /    PARENT INDUCTION                                      ROUND OPTICAL COMPARISON", 10, TEAL, "bold")
    text(.065, .897, "How much pressure can circulation supply?", 22, INK, "bold")
    text(.065, .849, "The same field budget supports two kinds of circulation. Both give the wrong sign for the first lepton contrast.", 10.7, MUTED)
    text(.065, .784, "1    Starting with zero flow", 13, INK, "bold")
    ax = axes([.11, .565, .52, .172])
    t = np.array(trace["tau_over_pi"])/2
    ax.axhline(0, color="#8e9ca4", lw=.9)
    for ys, color in [(trace["tone"], BLUE), (trace["pressure"], TEAL)]:
        ax.plot(t, np.array(ys)/max(ys), color=color, lw=2.1)
    ax.set(xlim=(0, 4), ylim=(-1.08, 1.08), xticks=range(5), yticks=[-1, 0, 1])
    text(.37, .50, "Elapsed optical time in units of 2π", 9.5, MUTED, ha="center")
    text(.676, .716, "Signed circulation", 11, BLUE, "bold")
    text(.676, .683, "The main flow reverses.", 10)
    text(.676, .638, "Mean split pressure", 11, TEAL, "bold")
    text(.676, .605, "Both directions store energy.", 10)
    text(.676, .548, "Each curve uses its own peak.", 9.5, MUTED)
    text(.065, .429, "2    Comparing the supply with the family requirement", 13, INK, "bold")
    ax = axes([.30, .19, .60, .197])
    values = [orbit["pressure"], f["launch"][-1]["peak"], f["upper_at_reference"], f["round_lower"]]
    labels = ["Steady circulation", "Reversing flow, peak", "Budget ceiling", "Required mean exceeds"]
    ax.set(xscale="log", xlim=(1e-9, 1e3), ylim=(-.4, 3.5), yticks=[], xticks=10.**np.arange(-9, 4, 3))
    for j, (val, label, color, tag) in enumerate(zip(values, labels, [BLUE, TEAL, INK, RED],
                                                    ["6.51 × 10⁻⁹", "4.45 × 10⁻⁸", "0.001424", "54.10"])):
        ax.plot([1e-9, val], [j]*2, color=color, lw=2)
        ax.scatter([val], [j], s=52, color=color, zorder=4)
        ax.text(val*1.85, j, tag, va="center", color=color, fontsize=10, weight="bold")
        ax.text(.53e-9, j, label, va="center", ha="right", color=color, fontsize=10.5)
    text(.065, .106, "Mean split pressure on a logarithmic scale. Each labeled step multiplies the pressure by 1,000.", 10, MUTED)
    text(.065, .052, "The steady state is linearly unstable. The ceiling assumes unit conversion and only the saved field energy.", 10.3, INK)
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
