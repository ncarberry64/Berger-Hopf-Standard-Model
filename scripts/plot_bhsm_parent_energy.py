"""Draw the energy returned to the parent and the independent correction test."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT/"artifacts/systems/parent_energy.png"
INK, GREY, PAPER = "#152e46", "#4a6171", "#fcfaf5"
BLUE, TEAL, RUST = "#2d579a", "#006e65", "#a64921"


def render():
    data = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    trace = data["motion"]["trace"]
    time = np.array([r["time"] for r in trace])
    e = np.array([r["e"] for r in trace])
    mu = np.array([r["mu"] for r in trace])
    post = data["correction"]["after_comparison"]
    trial = data["correction"]["before_comparison"]
    fig = plt.figure(figsize=(11, 8.4), facecolor=PAPER)

    def label(x, y, text, size=10, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", weight=weight)

    label(.07, .952, "BHSM     /     MATCHED PARENT ENERGY", 10, TEAL, "bold")
    label(.068, .895, "How much energy stays with the excitation?", 21, weight="bold")
    label(.07, .844, "Both trials start with the same moving surface. The energy of the empty parent is subtracted at each time.", 11, GREY)
    label(.07, .772, "Moving surface with a responding field", 12, weight="bold")
    ax = fig.add_axes([.104, .476, .543, .258], facecolor=PAPER)
    for y, color in [(e, BLUE), (e[0]-e, TEAL)]:
        ax.plot(time, y, color=color, lw=2.8)
        ax.scatter([time[-1]], [y[-1]], color=color, s=33, zorder=4)
    ax.plot(time, mu, "--", color=BLUE, lw=1.5)
    ax.plot(time, mu[0]-mu, "--", color=TEAL, lw=1.5)
    ax.axhline(e[0], lw=1, color=GREY, ls=(0, (3, 4)))
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#d5dee1")
    ax.set_axisbelow(True)
    ax.set(xlim=(0, 275), ylim=(-.3, 16.2), xticks=np.arange(0, 271, 45), yticks=np.arange(0, 17, 4))
    ax.tick_params(length=0, colors=GREY, labelsize=9, pad=5)
    label(.371, .428, "Elapsed time in the shared model clock", 9.5, GREY, ha="center")
    label(.69, .713, f"{e[0]:.3f}    initial excess", 11, GREY, "bold")
    label(.69, .649, f"{e[-1]:.3f}    still present", 12, BLUE, "bold")
    label(.69, .606, f"{e[0]-e[-1]:.3f}    transferred out", 12, TEAL, "bold")
    label(.69, .515, "Electron values in model units.\nThe muon curves overlap these\nat this scale.", 10, GREY)
    label(.07, .357, "How much larger must the muon correction be?", 13, weight="bold")
    label(.07, .312, "Compare the absolute energy reductions in tau units. Set the electron reduction to 1 in each comparison.", 10, GREY)
    target = post["required_mu_over_e_reduction"]
    q = trial["stationary_contact"]["mu_over_e_reduction"]
    for y, title, color, ratio in [(.237, "Required by the archive", RUST, target),
                                   (.163, "Moving contact model", BLUE, q)]:
        label(.07, y, title, 10.5, color, "bold")
        ax = fig.add_axes([.337, y-.012, .491, .024], facecolor=PAPER)
        ax.set(xlim=(0, 65), ylim=(0, 1))
        ax.barh(.5, 65, height=1, color="#e5e9e8")
        ax.barh(.5, ratio, height=1, color=color)
        ax.set_axis_off()
        label(.928, y, f"{ratio:.3f} ×", 12, color, "bold", "right")
    label(.07, .09, "The stationary contact and the radial release are separate tests. The lower comparison uses one signed energy correction.", 9.4, GREY)
    label(.07, .051, "The energy differences are conditional. Neither calculation establishes an isolated particle mass.", 9.4, GREY)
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
