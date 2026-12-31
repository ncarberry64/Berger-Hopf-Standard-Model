"""Compare the moving signal, spatial variation and mixing losses on free release."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/self_organization.png"
INK, MUTED, TEAL, RED, BLUE = "#142e45", "#496073", "#006e69", "#a44520", "#275999"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    runs = data["flow"]["runs"]
    trace = runs["5"]["trace"]
    t = np.array(trace["turns"])
    fig = plt.figure(figsize=(11, 8.3), facecolor="#fbfaf6")
    def note(x, y, message, size=11, color=INK, weight="normal", ha="left"):
        fig.text(x, y, message, color=color, fontsize=size, weight=weight, ha=ha, va="center")

    def axes(rect):
        ax = fig.add_axes(rect, facecolor="none")
        ax.spines[:].set_visible(False)
        ax.tick_params(colors=MUTED, labelsize=9, length=0, pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#d8dfe0", lw=.7)
        return ax

    note(.07, .948, "BHSM   /   GEOMETRY AND FLOW                                  FINITE OPTICAL PARENT", 10, TEAL, "bold")
    note(.07, .892, "A pattern forms and keeps changing", 22, INK, "bold")
    note(.07, .839, "The pair starts locally neutral. Only rigid rotation is supplied to the incoming flow.", 11, MUTED)
    note(.07, .776, "The measured differential reverses four times in the sixth return", 13, INK, "bold")
    note(.935, .776, "Winding 5", 10, TEAL, "bold", "right")
    ax = axes([.112, .50, .82, .24])
    ax.axvspan(5, 6, color="#daebe6")
    ax.axhline(0, lw=1.1, color=INK)
    ax.plot(t, 1000*np.array(trace["signal"]), color=TEAL, lw=1.85)
    ax.set(xlim=(0, 6), ylim=(-1.25, 1.25), xticks=range(7), yticks=[-1, -.5, 0, .5, 1])
    ax.set_ylabel("Signal  ×  1,000", color=MUTED, fontsize=10, labelpad=8)
    ax.set_xlabel("Full return periods", color=MUTED, fontsize=10, labelpad=5)
    note(.07, .391, "Spatial field in the sixth return", 12.6, INK, "bold")
    note(.548, .391, "Energy transferred by mixing", 12.6, INK, "bold")
    ax = axes([.112, .163, .337, .164])
    idx = np.arange(4)
    for key, col, dx, label in (("mean_size", BLUE, -.18, "Mean size"), ("swing", RED, .18, "Variation")):
        values = [runs[n]["periods"][-1][key]*1000 for n in ("1", "3", "5", "7")]
        ax.bar(idx+dx, values, width=.34, color=col, label=label)
    ax.set(xticks=idx, xticklabels=["1", "3", "5", "7"], yticks=[0,.4,.8,1.2], ylim=(0,1.23))
    ax.set_xlabel("Winding supplied at launch", color=MUTED, fontsize=9.5, labelpad=6)
    ax.set_ylabel("Size  ×  1,000", color=MUTED, fontsize=9.5, labelpad=7)
    ax.legend(loc="upper left", frameon=False, fontsize=9, labelcolor=INK, handlelength=1.1)
    ax = axes([.59, .163, .342, .164])
    ax.fill_between(t, trace["loss"], color="#e4e9f0")
    ax.plot(t, trace["loss"], lw=2, color=BLUE)
    ax.set(xticks=range(7), yticks=[0,.05,.10,.15], xlim=(0,6), ylim=(0,.18))
    ax.set_xlabel("Full return periods at winding 5", color=MUTED, fontsize=9.5, labelpad=6)
    note(.07, .047, "Variation is the root mean square about the mean field. Energy and field values use the optical model's units.", 10, MUTED)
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
