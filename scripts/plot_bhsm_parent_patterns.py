"""Compare simultaneous relaxation and the pressure rebound using only the saved readings."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

BASE = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
OUT = BASE/"parent_patterns.png"
INK, MUTED, LINE = "#112F40", "#456073", "#D6E0E4"
COLORS = {"pressure": "#B6441F", "magnetic": "#285AB1", "column": "#007366"}


def render():
    cases = json.loads((BASE/"parent_patterns.json").read_bytes())["results"]["finite"]["cases"]
    fig = plt.figure(figsize=(11, 7.25), facecolor="white")
    def label(x, y, msg, size=10, color=INK, bold=False, **kwargs):
        fig.text(x, y, msg, va="center", fontsize=size, color=color,
                 weight="bold" if bold else "normal", **kwargs)

    label(.065, .939, "When does pressure recover with the excitation?", 19, bold=True)
    label(.065, .883, "Each curve tracks the difference from the undisturbed motion, as a share of its first round trip.", 11, MUTED)
    for x, k, name in zip([.065, .26, .425], COLORS, ["Pressure", "Magnetic field", "Excitation"], strict=True):
        label(x, .82, name, 11, COLORS[k], True)
    label(.64, .82, "Solid and dashed lines show opposite turns.", 9.6, MUTED)
    t = np.arange(1, 17)
    for j, (axis, name) in enumerate([("ray", "Turn toward the returning flow"),
                                       ("total", "Turn with the full acceleration")]):
        left = .086+j*.478
        ax = fig.add_axes([left, .33, .384, .38])
        label(left, .754, name, 12, bold=True)
        ax.set_xlim(1, 16)
        ax.set_ylim(.888, 1.022)
        ax.set_xticks([1, 4, 8, 12, 16])
        ax.set_yticks([.90, .95, 1.])
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.tick_params(length=0, colors=MUTED, pad=7)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color=LINE)
        ax.axhline(1, color=MUTED, lw=.9)
        ax.set_xlabel("Round trips since 1158", color=MUTED, labelpad=9)
        for k, color in COLORS.items():
            for sign in ("plus", "minus"):
                vals = cases[axis+"_"+sign]["rms"][k]["ratios"]
                ax.plot(t, vals, color=color, lw=2.3 if sign == "plus" else 1.4,
                        ls="-" if sign == "plus" else "--", clip_on=False)
        label(left, .183, ["Pressure rebounds by trip 11.", "All three differences shrink overall."][j],
              11.5, COLORS["pressure"] if not j else INK, True)
        label(left, .134, ["Both diagonal loads grow as shear falls.", "All four pressure differences fall."][j], 10, MUTED)
    label(.065, .053, "BHSM  /  Electron trial     •     Equal initial energy     •     Pressure summaries compare trips 13–16 with trips 1–4.", 9.4, MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=130, metadata={"Software": "BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    blob = render()
    if render() != blob:
        raise SystemExit("Inconsistent rendering")
    if args.write:
        OUT.write_bytes(blob)
    if blob != OUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUT.name)
