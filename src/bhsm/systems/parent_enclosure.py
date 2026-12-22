"""AE3 median motion and the round diagonal-Sp(1) boundary attachment.

The median is in the parent orbit coordinate. It does not cut an intrinsic
latitude out of the quotient M4 spatial slice.
"""
from fractions import Fraction as Q

from .enclosure_balance import crossing
from .phase_bounds import check


def _q(x):
    """Use the supplied decimal for numerical histories, no tolerance tests."""
    if isinstance(x, bool):
        raise TypeError("require a number")
    return Q(str(x))


def _strings(values):
    return {k: str(v) for k, v in values.items()}


def median_rate(left_rate, right_rate, join_density, radial_scale, lapse=1, shift=0):
    """Rates of the two fixed-coordinate partial integrals, evaluated at the median.

    The metric uses C²(dchi + shift dt)² - lapse² dt². The density is W_J*C.
    The returned speed is relative to the normal observers on the time slice.
    """
    left, right, density, c, n, b = map(
        _q, (left_rate, right_rate, join_density, radial_scale, lapse, shift))
    check(min(c, n, density) > 0, "nonregular median or degenerate metric")
    chi_dot = (right-left)/(2*density)
    speed = c*(chi_dot+b)/n
    check(abs(speed) < 1, "timelike material cut required")
    return chi_dot, speed


def lift(radius, speed, ratio, log_ratio_rate, trace):
    """Round attachment with supplied B/A and d log(B/A)/dt on the boundary.

    Return log loads conjugate to the two parent radii for the supplied
    integrated M4 spatial trace alone. Keep the parent and bulk equations open.
    """
    r, dr, k, rate, stress = map(_q, (radius, speed, ratio, log_ratio_rate, trace))
    check(r > 0 and k > 0, "positive radius and ratio required")
    a2, b2 = r*r*(1+1/k**2), r*r*(1+k**2)
    h = dr/r
    ha, hb = h-rate/(1+k*k), h+rate*k*k/(1+k*k)
    wa = b2/(a2+b2)
    wb = 1-wa
    work = -stress*(wa*ha+wb*hb)
    check(a2*b2/(a2+b2) == r*r and hb-ha == rate and work == -stress*h,
          "radius or work attachment failed")
    return {
        "A_squared": a2, "B_squared": b2, "fiber_squared": a2+b2,
        "log_A_rate": ha, "log_B_rate": hb, "log_fiber_rate": wb*ha+wa*hb,
        "M4_log_load_A": wa*stress, "M4_log_load_B": wb*stress, "M4_work_rate": work,
    }


def homothetic(radius, speed, trace=None):
    """Return exact scalar factors on the symmetric parent with join scale 2R.

    speed is dR/d proper time. A changing radius does not imply matter crossing.
    """
    r, dr = map(_q, (radius, speed))
    geometric = lift(r, dr, 1, 0, 0 if trace is None else trace)
    if trace is None:
        geometric = {k: v for k, v in geometric.items() if not k.startswith("M4_")}
    # At pi/4, W_J=1/4 and C=2R. Reflection cancels the two
    # fixed-side rates. Drop their common part before taking the difference.
    coordinate, normal = median_rate(0, 0, r/2, 2*r)
    return _strings({
        **geometric, "chi_over_pi": Q(1, 4), "chi_rate": coordinate,
        "proper_normal_speed": normal, "proper_depth_over_pi": r/2,
        "proper_depth_speed_over_pi": dr/2,
        "parent_area_over_4pi4": 8*r**6, "parent_area_speed_over_4pi4": 48*r**5*dr,
        "M4_volume_over_2pi2": r**3, "M4_volume_speed_over_2pi2": 3*r*r*dr,
    })


def axis_lift(A, C, h, k, pt, pl):
    """Conditional Berger lift with the round-fiber volume normalized by A²C.

    The input rates are logarithmic. pt, pl are *integrated* per-axis
    pressures. Use the same proper time for the intrinsic and parent trace.
    """
    a, c, h, k, pt, pl = map(_q, (A, C, h, k, pt, pl))
    check(min(a, c) > 0, "positive Berger lengths required")
    volume = a*a*c  # divided by 2 pi²
    fiber = 8*volume  # L_F cubed
    area = volume*fiber
    theta = 2*h+k
    mean_work = -(2*pt+pl)*theta/3
    shape_work = -2*(pl-pt)*(k-h)/3
    work = -2*pt*h-pl*k
    check(mean_work+shape_work == work, "shape work mismatch")
    normal = Q(0)  # reflection fixes the median, with zero radial shift
    return {
        "scope": "conditional horizontal extension, parent dynamics open",
        "anisotropy_in_metric_or_rate": a != c or h != k,
        **_strings({
            "M4_volume_over_2pi2": volume, "M4_volume_speed_over_2pi2": theta*volume,
            "fiber_cubed": fiber, "log_fiber_rate": theta/3,
            "parent_area_over_4pi4": area, "parent_area_speed_over_4pi4": 2*theta*area,
            "proper_normal_speed": normal,
            "axial_minus_transverse_cross_entry": a*a-c*c,
            "axial_minus_transverse_cross_entry_rate": 2*(a*a*h-c*c*k),
            "M4_work_rate": work, "mean_work_rate": mean_work, "shape_work_rate": shape_work,
        }),
    }


def _eta_control(rate):
    """At join scale 2, an infinitesimal f = chi + epsilon sin(2 chi).

    This is a full-orbit kinematic variation outside the fixed half-cap gauge.
    The test density is a passive unit tracer comoving with the round parent.
    """
    left = 2*rate/6
    chi_dot, normal = median_rate(left, -left, Q(1, 2), 2)
    area = Q(8)  # area / (4 pi^4)
    flux = area*crossing((0, 0, 0), (1, 0, 0), normal)[0]
    # Differentiate the integrated inside tracer number independently.
    # The volume form / (4 pi^4) is 2^7 sin^3 chi cos^3 chi dchi.
    inside = Q(2**7, 8)*chi_dot
    check(inside+flux == 0, "missing movement in the parent flux")
    return _strings({"chi_rate": chi_dot, "proper_normal_speed": normal,
                     "outward_tracer_rate_over_4pi4": flux,
                     "inside_tracer_rate_over_4pi4": inside})


def audit():
    left = _eta_control(Q(3, 20))
    right = _eta_control(Q(-3, 20))
    first = lift(1, "1/5", 1, 0, 6)
    second = lift(1, "1/5", 2, "1/2", 6)
    check(first["fiber_squared"] != second["fiber_squared"]
          and first["M4_work_rate"] == second["M4_work_rate"]
          and Q(left["proper_normal_speed"]) == -Q(right["proper_normal_speed"]) != 0,
          "lost invisible direction")
    axis = axis_lift(3, Q(8, 9), "1/5", "-2/5", 3, 5)
    check(axis["parent_area_speed_over_4pi4"] == "0" and axis["shape_work_rate"] == "4/5",
          "lost volume-preserving shape work")
    return {
        "scope": "conditional quotient kinematics and full-orbit controls",
        "volume_preserving_axis_test": axis,
        "same_M4_radius_and_rate": [_strings(first), _strings(second)],
        "opposite_eta_rates": [left, right],
        "homogeneous_scalar_gives_regular_local_M4_cut": False,
        "physical_local_boundary": None,
        "parent_field_equations_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
