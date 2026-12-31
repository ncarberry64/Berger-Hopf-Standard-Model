"""Visual comparison of the two moving-radius responses and small radial recovery."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator
from scipy.linalg import expm

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/lepton_environment.png"
INK, LIGHT, PAPER = "#152e46", "#4a6171", "#fcfaf5"
BLUE, TEAL, ORANGE = "#2d579a", "#006e65", "#a64921"


def render():
    rows = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]["dilation"]
    trial = rows["linear_renewal"]
    fig = plt.figure(figsize=(11, 8.2), facecolor=PAPER)

    def note(x, y, text, size=10, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", weight=weight)

    note(.069, .95, "BHSM    /    ELECTRON AND MUON                                       SHARED PRESSURE TEST", 10, TEAL, "bold")
    note(.068, .895, "How changing size affects the magnetic response", 20, weight="bold")
    note(.069, .84, "The current responds very differently in the two modes. The moment also depends on the size of the path.", 11, LIGHT)

    note(.069, .768, "Response to a weak field", 11, weight="bold")
    note(.606, .768, "Muon slope divided by electron slope", 11, weight="bold", ha="center")
    note(.93, .768, "Ratio", 11, weight="bold", ha="right")
    ax = fig.add_axes([.395, .547, .425, .19], facecolor=PAPER)
    ax.set_xscale("log")
    ax.set_xlim(.7, 1.55e5)
    ax.set_ylim(-.5, 2.5)
    ax.set_xticks(10.**np.arange(6), ["1", "10", "100", "1,000", "10,000", "100,000"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.grid(axis="x", color="#d5dee1", lw=.85)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="x", length=0, labelsize=9, colors=LIGHT)
    ax.axvline(1., color=INK, lw=1.)
    for i, (label, key, color) in enumerate([
            ("Moment, radius held fixed", "d_moment_d_B_fixed", ORANGE),
            ("Current, radius adjusts", "d_current_d_B_moving", BLUE),
            ("Moment, radius adjusts", "d_moment_d_B_moving", TEAL)]):
        ratio = trial["mu_over_e"][key]
        y = .547+.19*(2.5-i)/3
        note(.069, y, label, 11, color, "bold")
        ax.plot([1., ratio], [2-i]*2, lw=3, color=color, solid_capstyle="round")
        ax.scatter([ratio], [2-i], s=100, zorder=5, color=color, edgecolor=PAPER)
        note(.93, y, f"{ratio:,.0f}" if ratio > 10 else f"{ratio:.5f}", 12, color, "bold", "right")
    note(.069, .48, "The moment slope switches from negative to positive for both modes when the radius can adjust.", 10.5, LIGHT)

    note(.069, .405, "After a small displacement", 13, INK, "bold")
    ax = fig.add_axes([.098, .156, .47, .20], facecolor=PAPER)
    time = np.linspace(0, 400, 801)
    ax.set_yscale("log")
    ax.set_ylim(.002, 1.28)
    ax.set_xlim(0, 400)
    ax.set_yticks([1, .1, .01, .003], ["100%", "10%", "1%", "0.3%"])
    ax.set_xticks([0, 100, 200, 300, 400])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#d5dee1")
    ax.tick_params(length=0, colors=LIGHT, labelsize=9, pad=5)
    ax.plot(time, np.ones_like(time), color=ORANGE, lw=2)
    for mode, style in [("e", "-"), ("mu", "--")]:
        case = trial["cases"][mode]
        k = case["frozen_stiffness"]
        w = 1/(4*np.pi*case["radius"]**2)
        mat = np.array([[0., 1., 0.], [-k, 0., w], [1., 0., -1.]])
        u, v, z = np.array([expm(t*mat)[:, 0] for t in time]).T
        fraction = (v*v+(k-w)*u*u+w*(z-u)**2)/k
        assert abs(fraction[-1]-case["radial_functional_at_400"]) < 1.e-8
        ax.plot(time, fraction, style, color=BLUE if mode == "e" else TEAL, lw=2.5)
    note(.33, .107, "Time in units of the equilibrium crossing time", 9, LIGHT, ha="center")
    note(.625, .35, "Fixed supply", 11, ORANGE, "bold")
    note(.625, .313, "The disturbance keeps oscillating.", 10, LIGHT)
    note(.625, .255, "Renewing supply", 11, TEAL, "bold")
    note(.625, .19, "The two curves overlap. Each retains\nabout 0.27% of the initial disturbance\nmeasure after 400 time units.", 10, LIGHT)
    note(.069, .042, "Conditional optical modes. The radial measure is separate from particle survival and the finite-field slopes from g−2.", 9, LIGHT)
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
    raw = render()
    if render() != raw:
        raise SystemExit("Rendering changed between passes")
    if args.write:
        OUTPUT.write_bytes(raw)
    if raw != OUTPUT.read_bytes():
        raise SystemExit("Check the numerical input, plotting version and fonts")
    print("Verified", OUTPUT.name, matplotlib.__version__)
