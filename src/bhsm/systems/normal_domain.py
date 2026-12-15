"""Conditional half-density domain and the AE3 carrier on the identity cap."""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check


def form(reflected):
    """Cap boundary contributions per |g(median)|² after integration by parts."""
    left = Q(1, 2)
    right = left if reflected else -left  # derivative runs from the other pole
    jump = -left-right
    return {"left_boundary": -left, "right_boundary": -right,
            "full_contact": jump, "even_left_log_derivative": -jump/2}


def carrier(rho):
    """Normalized folded density. rho is distance in angle from the pole."""
    check(0 <= rho <= mp.pi/2, "require a point on the identity cap")
    tau = 4*mp.sin(rho)**2/mp.pi
    area = (2*rho-mp.sin(2*rho))/mp.pi
    weight = area*(2-area)
    return {"tau": tau, "sigma": (area-1)/2, "Lambda": weight,
            "Lambda_prime": 2*(1-area)*tau, "P_star": 15*tau*weight**2/8}


def audit():
    """Check both transmission forms and the normalized carrier control."""
    plain, mirrored = form(False), form(True)
    check(plain["full_contact"] == 0 and mirrored["full_contact"] == -1,
          "normal form boundary terms")
    check(mirrored["even_left_log_derivative"] == Q(1, 2), "incorrect cusp slope")
    norm = 1-2*Q(1, 3)+Q(1, 5)
    with mp.workdps(46):
        def integral(function):
            return mp.pi/2*mp.quad(lambda t: function(carrier(t*mp.pi/2)), [0, 1])

        unit = integral(lambda q: q["P_star"])
        check(abs(unit-1) < mp.mpf("1e-40"), "carrier probability")
        extra = integral(lambda q: q["tau"]*q["Lambda_prime"]**2)*15/8
        check(extra > 0, "carrier cannot preserve this eigenfunction")
        quotient = mp.nstr(mp.mpf(3)/4+extra, 22)
    return {
        "scope": "conditional squared normal operator on the oriented identity join",
        "assumptions": ["angular length pi, proper length element R d rho",
                        "Dirichlet half-density at both poles, even squared sector"],
        "oriented": {k: str(v) for k, v in plain.items()},
        "reflected_first_order": {k: str(v) for k, v in mirrored.items()},
        "before_carrier": {"cap_probability": "(4/pi) sin^2 rho",
                           "eigenvalue_times_R_squared": "3/4", "zero_mode": False},
        "carrier": {"mean_Lambda_squared": str(norm),
                    "normalization": str(1/norm), "probability": "(15/8) tau Lambda^2",
                    "rayleigh_times_R_squared": quotient, "eigenfunction": False},
        "inverse_Lambda_on_uncarried_sine_is_L2": False,
        "off_shell_material_identification_derived": False,
        "physical_normal_domain_selected": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
