"""Tip stress of the comparison and tests for a regular contact contour."""
from math import pi

import numpy as np

from .gap_metric import require
from .spike_flow import velocity


def arc(row, tip, radius, samples=256):
    """Integrate the gradient stress from face to face without joining the cut."""
    a, b, c = row["a"], row["b"], row["C"]
    inner = tip == "inner"
    require(tip in ("inner", "outer") and 0 < a < b < 1, "separated tips")
    require(0 < radius < min(2*a, b-a, 1-b), "isolated tip")
    theta = (np.arange(samples)+.5)*(2*pi/samples)+(pi/2 if inner else -pi/2)
    n = np.exp(1j*theta)
    w = velocity(1j*(a if inner else b)+radius*n, a, b, c)
    # j_x+i j_y is conjugate to the complex analytic current.
    # (|j|²/2 I - j tensor j)n is encoded by -j² conjugate(n)/2.
    traction = -.5*np.conj(w)**2*np.conj(n)
    local = traction*np.conj(n)
    scale = row[tip+"_tip"]/(2*radius)
    require(scale > 0, "nonzero singular coefficient")
    resultant = 2*pi*radius*traction.mean()
    return dict(radius=radius, samples=samples,
                scaled_normal_mean=float(local.real.mean()/scale),
                scaled_normal_min=float(local.real.min()/scale),
                scaled_normal_max=float(local.real.max()/scale),
                scaled_shear_peak=float(max(abs(local.imag))/scale),
                resultant=[float(resultant.real), float(resultant.imag)])


def shape_mode(n, fraction):
    """Normalized support-function mode under a specified radius of curvature."""
    require(type(n) is int and n >= 1 and abs(fraction) < 1, "convex loop test")
    require(n != 1 or fraction == 0, "first harmonic prevents closure")
    return 0 if n == 1 else fraction/(1-n*n)


def audit(flow, periods):
    ref = flow["by_gap"]["quarter"]
    rows = {}
    for key, sign in (("inner", -1), ("outer", 1)):
        coef = ref[key+"_tip"]
        arc_data = [arc(ref, key, r["reference_radius"]) for r in flow["quarter_contours"]]
        require(all(abs(v["resultant"][0]) < 1.e-11 and
                    abs(v["resultant"][1]-sign*pi*coef) < 1.e-11 for v in arc_data),
                "stress contour resultant")
        last = arc_data[-1]
        require(last["scaled_normal_min"] < -.97 and last["scaled_normal_max"] > .97
                and last["scaled_shear_peak"] > .97, "constant pressure test")
        rows[key] = arc_data
    # Each positive singular coefficient leaves a nonzero tip resultant.
    require(all(max(r["inner_tip"], r["outer_tip"]) > 0 for r in periods["cases"].values()),
            "distinct screening ends")
    return dict(scope="local gradient stress and a separate regular thin interface test",
                assumptions=["quadratic current comparison, stress before angular averaging",
                             "positive smooth effective normal load and balanced tangential jump for loop test",
                             "fixed reference scale, planar section, prescribed curvature radius"],
                arcs=rows, fractional_curvature_radius_input=.5,
                support_fraction={str(m): shape_mode(m, .5) for m in (2, 4, 8)},
                tip_intensity_is_uniform_normal_pressure=False, closed_interface_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
