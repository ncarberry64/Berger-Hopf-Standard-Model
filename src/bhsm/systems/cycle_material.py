"""Lorentzian join material and local solvability of a width pulse."""
from fractions import Fraction as Q
from math import asin, cos, exp, log, pi, sin

from .gap_metric import fmt, require
from .recovery_pressure import moments

C = 22528/(4725*pi*pi)
I_WIDTH = 15675392/(38201625*pi*pi)
WIDTH_FORCE = 2048/(2205*pi*pi)


def material_angle(x, width):
    """Reflected left-cap angle f realizing the exact pushed label at fixed C_radial."""
    require(0 <= x <= pi/2 and width < log(2)/2, "smooth simple-pole material branch")
    c, s = cos(x), sin(x)
    return .5*asin(min(1., c/(c*c+exp(-2*width)*s*s)))


def join(radius, kappa):
    """Full two-sided join, identity f at rest. No orbit normalization divided out."""
    require(radius > 0 and kappa > 0, "positive join scales")
    X = 7/radius**2
    K = kappa+X**3
    U = kappa*X/2+X**4/8
    V0 = pi**4*radius**7/2
    inertia = V0*C*K
    D = K-3*X**2/(4*inertia**2)
    d = 2*V0*(U-K/(8*inertia**2))
    require(D > 0 and d > 0, "positive material kinetic coefficient and carrier cost")
    return {"volume": V0, "X": X, "legendre": D, "hopf": inertia, "carrier_force": d,
            "width_inertia": V0*D*I_WIDTH,
            "width_gradient": WIDTH_FORCE*(d-4*V0*D/radius**2)}


def residual(radius, kappa, pressure, normal, *, increment=False):
    """Coefficients of the Euler energy gradient per depth at identity material.

    With increment=True subtract the common frozen join gradient only.
    The mass on the left is the material inertia of the parent, never a
    second copy of the measured charge or a zero subtracted inertia.
    """
    a = join(radius, kappa)
    inertia_density = a["legendre"]*a["volume"]
    d = 0. if increment else a["carrier_force"]
    direct = 0. if increment else 4*inertia_density/radius**2
    A, B, J, Dn = moments(pi*pi)
    M = d*(2/3-C)+pressure*A+normal*J
    q3 = d-320*normal/pi**2
    zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
    load = (0. if increment else a["width_gradient"])+pressure*B+normal*Dn
    return {
        "moment": M,
        "linear": 16*M/pi,
        "fifth_after_moment_removal": -4*(q3+direct)/pi,
        "sixth": -128*pressure/(3*pi**3*zeta),
        "inertia_sixth": 8*inertia_density/(3*pi),
        "projected_width_acceleration": -load/a["width_inertia"],
    }


def audit(recovery, restoration, induction, parent, finite):
    old = recovery["results"]["material"]
    zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
    require(old["incompatible_for_nonzero_trace"] and
            fmt(zeta) == finite["results"]["return"]["zeta"] and
            fmt(C) == parent["results"]["material"]["inertia_shape_integral"] and
            not restoration["results"]["odd_contact"]["pole_stress_resolved"] and
            not induction["parent_solved"], "same folded material comparison")
    # The fractional loss is 3X^2/(4 I^2 K) <= 3/(4(V0 C)^2 X^7).
    lower_volume = Q(22528, 9450)*Q("3.14")**2
    require(3/(4*lower_volume**2*7**7) < Q("1.65e-9"), "join kinetic sign")
    A, B, J, Dn = moments(pi*pi)
    require(fmt(-A/J) == old["normal_derivative_over_trace_needed_at_tip"]
            and fmt(B-A*Dn/J) == old["width_derivative_over_trace_if_tip_regular"],
            "saved normalization cancellation")
    gradient = B-A*Dn/J
    require(gradient > 0 and I_WIDTH > 0 and zeta > 1, "projection and polar signs")
    return {
        "scope": "smooth reflected material evolution on the folded round join",
        "assumptions": ["same normalized angular reading, dressed normal cost only",
                        "regular simple poles and fixed nonzero angular pressure trace at the test time",
                        "localized Lorentzian eta and existing odd Hopf inertia, no other material source"],
        "smooth_push_width_supremum_excluded": fmt(log(2)/2),
        "q4_slope_at_zero": "1/2",
        "kinetic_fraction_lost_to_Hopf_below": "1.65e-9",
        "width_inertia_over_V0_D": fmt(I_WIDTH),
        "increment_width_acceleration_times_V0_D_over_trace_if_tip_regular": fmt(-gradient/I_WIDTH),
        "force_gradient_sixth_per_trace_at_identity": fmt(-128/(3*pi**3*zeta)),
        "extra_gradient_sixth_required_per_trace_at_identity": fmt(128/(3*pi**3*zeta)),
        "smooth_cycle_with_only_the_tested_terms": False,
        "pointwise_return_solved": False,
        "different_material_transport_excluded": False,
        "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
