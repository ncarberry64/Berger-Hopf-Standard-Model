"""Plot the quarter-opening streamlines and local current intensity level sets."""
import argparse
from io import BytesIO
from math import asin, pi, sin, sqrt
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from bhsm.systems import spike_flow as flow

OUTPUT = ROOT/"artifacts/systems/spike_flow.png"
INK, MUTED, RULE = "#152F49", "#496377", "#C9D8E3"
MIDDLE, OUTSIDE, CUT = "#007B70", "#3165B4", "#AE451E"
DPI = 160


def crossing(row, level):
    """Invert the integrated cut flux at a given positive stream function."""
    k, c = flow.K, row["C"]
    a, b = sin(k*row["a"])**2, sin(k*row["b"])**2
    middle = level < row["through"]/2

    def density(t):
        if middle:
            u = a*sin(t)**2
            return (c-u)/(k*sqrt((1-u)*(b-u)))
        u = 1-(1-b)*sin(t)**2
        return (u-c)/(k*sqrt(u*(u-a)))

    target = level if middle else 1-level
    t = brentq(lambda t: quad(density, 0., t)[0]-target, 0., pi/2)
    if middle:
        return asin(sqrt(a)*sin(t))/k
    return 1-asin(sqrt(1-b)*sin(t))/k


def streamlines(ax, row):
    """Trace j_y/j_x from x=0, then reflect both axes and orient arrows."""
    levels = (np.arange(11)+.5)/11
    seeds = [crossing(row, level) for level in levels]

    def rhs(x, y):
        w = flow.velocity(x+1j*y, row["a"], row["b"], row["C"])
        return -w.imag/w.real

    x = 1.94*np.linspace(0., 1., 641)**2
    run = solve_ivp(rhs, (0., x[-1]), seeds, method="DOP853", t_eval=x,
                    rtol=1.e-11, atol=1.e-13)
    if not run.success or np.any(np.diff(run.y, axis=0) <= 0):
        raise ValueError("unordered streamline solution")
    ax.set(xlim=(-1.94, 1.94), ylim=(-1.03, 1.03), aspect="equal")
    ax.set_xticks([-1.5, -1, -.5, 0., .5, 1, 1.5])
    ax.set_yticks([-1., -.625, -.25, 0., .25, .625, 1.])
    ax.set_yticklabels(["−1", "−0.625", "−0.25", "0", "0.25", "0.625", "1"])
    ax.set_xlabel("Along the strip  x")
    ax.set_ylabel("Across the strip  y")
    for i, (level, y) in enumerate(zip(levels, run.y)):
        color = MIDDLE if level < row["through"]/2 else OUTSIDE
        for sign in (-1., 1.):
            ax.plot(np.r_[-x[:0:-1], x], sign*np.r_[y[:0:-1], y], lw=1.25, color=color)
            side = (-1)**i
            mid = .80 if i % 2 else 1.06
            xa, xb = side*mid-.055, side*mid+.055
            ya, yb = sign*np.interp(np.abs([xa, xb]), x, y)
            ax.annotate("", (xb, yb), (xa, ya), arrowprops=dict(
                arrowstyle="-|>", mutation_scale=10, lw=1., color=color,
                shrinkA=0, shrinkB=0))
    for sign in (-1., 1.):
        ax.axhline(sign, color=INK, lw=1.4)
        ax.plot([0., 0.], [sign*row["a"], sign*row["b"]], lw=4.,
                color=CUT, solid_capstyle="butt")
    ax.plot([0], [row["a"]], "o", ms=9, mfc="none", mec=INK, mew=1.2)
    ax.text(.098, .332, "B", va="center", ha="center", fontsize=8.5, weight="bold")
    handles = [Line2D([], [], color=c, lw=2.4) for c in (MIDDLE, OUTSIDE, CUT)]
    p = row["through_share"]
    ax.legend(handles, [f"Through {p:.2%}", f"Around {1-p:.2%}", "Blocked"],
              loc="upper center", bbox_to_anchor=(.5, -.147), frameon=False,
              columnspacing=1.35, ncol=3, handlelength=1.7)


def contours(ax, row):
    """Find |j|² levels on 720 rays per contour, omitting the slit itself."""
    angle = np.linspace(pi/2+1.e-7, 5*pi/2-1.e-7, 720)
    rays = np.exp(1j*angle)
    ax.set(xlim=(-.026, .026), ylim=(-.031, .021), aspect="equal")
    ax.set_xticks([-.02, -.01, 0., .01, .02])
    ax.set_yticks([-.03, -.02, -.01, 0., .01, .02])
    ax.set_xlabel("Offset from the tip  x")
    ax.set_ylabel("Offset from the tip  y − 0.25")
    ax.grid(color="#DFE8EF", lw=.6)
    for scale, color in zip((.02, .005, .00125), (OUTSIDE, MIDDLE, "#783B91")):
        intensity = row["inner_tip"]/scale
        lo, hi = np.full_like(angle, scale/2), np.full_like(angle, 1.5*scale)
        for _ in range(45):
            r = .5*(lo+hi)
            w = flow.velocity(1j*row["a"]+r*rays, row["a"], row["b"], row["C"])
            inside = abs(w)**2 > intensity
            lo, hi = np.where(inside, r, lo), np.where(inside, hi, r)
        if np.max(abs(abs(w)**2/intensity-1.)) > 1.e-9:
            raise ValueError("intensity level solve")
        z = r*rays
        ax.plot(z.real, z.imag, color=color, lw=2., label=f"{intensity:.2f}")
    ax.plot([0., 0.], [0., .021], lw=3., color=CUT, solid_capstyle="butt")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.147), ncol=3,
              frameon=False, handlelength=1.25, columnspacing=1.2)


def render():
    row = flow.solve(.25, .625)
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.edgecolor": RULE, "xtick.labelsize": 9,
                         "ytick.labelsize": 9, "legend.fontsize": 9.5}):
        fig = plt.figure(figsize=(13.2, 6.7), facecolor="white")
        fig.text(.035, .92, "How the flow divides at two sharp ends", fontsize=21, weight="bold")
        fig.text(.035, .862, "Unit incident current in a strip. The same solution gives the routes and the local intensity.",
                 color=MUTED, fontsize=12)
        fig.text(.077, .772, "A    Paths through and around the opening", weight="bold", fontsize=12.5)
        fig.text(.667, .772, "B    Intensity near one tip  |j|²", weight="bold", fontsize=12.5)
        streamlines(fig.add_axes([.077, .217, .500, .523]), row)
        contours(fig.add_axes([.667, .217, .265, .523]), row)
        fig.add_artist(Line2D([.035, .965], [.077, .077], color=RULE, lw=1.,
                              transform=fig.transFigure))
        fig.text(.035, .032, "BHSM   /   Conditional planar comparison", color=INK, weight="bold", fontsize=9)
        fig.text(.965, .032, "Dimensionless surface coordinates. The contours end at the cut.",
                 color=MUTED, ha="right", fontsize=9.5)
        data = BytesIO()
        fig.savefig(data, dpi=DPI, format="png", metadata={"Software": "BHSM potential comparison"})
        plt.close(fig)
    return data.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    picture = render()
    if picture != render():
        raise ValueError("inconsistent figure")
    if not args.check:
        OUTPUT.write_bytes(picture)
    if OUTPUT.read_bytes() != picture:
        raise ValueError("render differs from tracked plot")
    print("Verified", OUTPUT.relative_to(ROOT))
