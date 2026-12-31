"""Compare two return times and the independently constrained static mass scale."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTPUT = Path(__file__).resolve().parents[1]/"artifacts/systems/charged_channels.png"
INK, GREY, PAPER = "#152e46", "#4a6171", "#fcfaf5"
BLUE, TEAL, RUST = "#2d579a", "#006e65", "#a64921"


def render():
    results = json.loads(OUTPUT.with_suffix(".json").read_bytes())["results"]
    returns = results["impulse"]["responses"]
    static = results["reaction"]
    fig = plt.figure(figsize=(10.6, 7.25), facecolor=PAPER)

    def label(x, y, text, size=10, color=INK, weight="normal", ha="left"):
        fig.text(x, y, text, fontsize=size, color=color, ha=ha, va="center", weight=weight)

    def panel(y, height, limits, ticks):
        ax = fig.add_axes([.195, y, .56, height], facecolor=PAPER)
        ax.set(xlim=limits, ylim=(-.5, 2.5), xticks=ticks, yticks=[])
        ax.grid(axis="x", color="#dfe5e3", lw=.8)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=GREY, labelsize=9)
        return ax

    label(.06, .945, "BHSM     /     CHARGED CHANNELS     /     TWO SEPARATE TESTS", 10, TEAL, "bold")
    label(.058, .877, "The tau response changes sign between returns", 18, weight="bold")
    label(.06, .817, "Scalar response to the same small impulse in three preparations, in optical units", 11, GREY)
    for x, name, color in [(.813, "First", BLUE), (.91, "Second", RUST)]:
        label(x, .755, name, 10, color, "bold", "center")
    ax = panel(.492, .24, (-3.1, 3.1), range(-3, 4))
    ax.axvline(0, color=GREY, lw=1.2)
    for j, (name, key) in enumerate(zip(["Electron", "Muon", "Tau"], ["e", "mu", "tau"])):
        a, b = [returns[key][k+"_return"] for k in ("first", "second")]
        y = .492+.08*(2.5-j)
        label(.06, y, name, 11, INK, "bold")
        ax.plot([a, b], [2-j]*2, color="#aababe", lw=2)
        for x, value, color in [(.813, a, BLUE), (.91, b, RUST)]:
            ax.scatter(value, 2-j, color=color, s=50, zorder=4, edgecolor=PAPER)
            label(x, y, f"{value:+.3f}".replace("-", "−"), 11, color, "bold", "center")

    label(.058, .395, "Matching both ratios would push the tau mass lower", 16, weight="bold")
    label(.06, .34, "Static positive response with the original calibration, in MeV", 11, GREY)
    ax = panel(.113, .195, (1580, 1800), [1600, 1650, 1700, 1750, 1800])
    for j, (name, value, color) in enumerate([
        ("Reference", static["empirical_reference"]["tau_MeV"], INK),
        ("Starting", static["starting_tau_MeV"], TEAL),
        ("Upper limit", static["absolute_tau_ceiling_if_ratios_match_MeV"], RUST),
    ]):
        y = .113+.065*(2.5-j)
        label(.06, y, name, 10.5, color, "bold")
        ax.scatter(value, 2-j, color=color if j < 2 else PAPER, s=55, zorder=4, edgecolor=color, lw=1.7)
        if j == 2:
            ax.annotate("", xy=(1581, 0), xytext=(value, 0),
                        arrowprops=dict(arrowstyle="->", lw=1.8, color=color))
        label(.79, y, f"{value:,.3f}", 11, color, "bold")
    label(.06, .039, "The upper limit applies only to the tested static law. The moving response above is a finite-time probe.", 9.5, GREY)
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
    print("Verified", OUTPUT.name)
