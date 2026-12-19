"""Transport the already normalized cap half-density and compare width loads."""
from fractions import Fraction as Q
from math import exp, pi, sqrt

from .gap_metric import fmt, require


def coefficients(dressed=True):
    """Exact trigonometric moments evaluated in floating point, see flow_normal.md."""
    if not dressed:
        return .75, .5, .5, 1.
    normal = .75+25/pi**2-2695/(24*pi**4)
    left = .5+315/(16*pi**2)-291863/(5760*pi**4)
    right = .5+15/(16*pi**2)-247973/(5760*pi**4)
    tangent = 1-2695/(32*pi**4)
    return normal, left, right, tangent


def spread(epsilon, dressed=True):
    """Normal form and squared tangent expectation under tan(y)=exp(epsilon)*tan(x)."""
    normal, left, right, tangent = coefficients(dressed)
    factor = exp(2*epsilon)
    return normal+left*(1/factor-1)+right*(factor-1), tangent*factor


def audit(prior):
    old = prior["results"]["parent_support"]
    rows = old["normal"]["rows"]
    require(set(rows) == {"e", "mu", "tau", "joint"} and not old["normal_state_equation_closed"],
            "saved contact controls")
    normal, left, right, tangent = coefficients()
    _, bare_left, bare_right, _ = coefficients(False)
    rate = 2*(right-left)
    angular = 4.5*tangent
    # Rational enclosures for both signs. These are independent of the
    # accuracy of the archived positive broadening loads.
    lo, hi = Q("3.14159"), Q("3.14160")
    lower = -75/(2*lo**2)+1463/(96*hi**4)
    upper = -75/(2*hi**2)+1463/(96*lo**4)
    require(Q("-3.644") < lower < upper < Q("-3.643")
            and 0 < 1-2695/(32*lo**4) and Q(9, 2)*(1-2695/(32*hi**4)) < Q(".61"),
            "sign of transported stress")
    need = {}
    for name, row in rows.items():
        load = float(row["outward_broadening_energy_derivative"])
        require(load > 0, "positive saved load")
        need[name] = {"saved_broadening_load": fmt(load),
                      "required_dE_dN_if_only_missing_term": fmt(-load/rate)}
    nu = (1+sqrt(10))/2
    require(2 < nu < 2.5, "pole orders")
    return {
        "scope": "oriented squared form, fixed material, pushforward of normalized cap probability",
        "bare_normal_rate": fmt(2*(bare_right-bare_left)),
        "dressed": {"normal": fmt(normal), "normal_rate": fmt(rate),
                    "normal_second_derivative": fmt(4*(left+right)),
                    "mean_tangent_squared": fmt(tangent),
                    "pushforward_has_square_integrable_preimage": True},
        "inverse_loads": need,
        "optional_squared_angular_comparison": {
            "k": "3/2", "angular_rate": fmt(angular), "combined_rate": fmt(rate+angular),
            "ground_exponent": fmt(nu), "lowest_dimensionless_value": fmt(nu**2-.25),
            "undressed_preimage_exponent": fmt(nu-3),
            "ground_has_square_integrable_preimage": False,
            "ground_radial_stress_after_volume_division_exponent": fmt(2*nu-5),
            "ground_volume_divided_stress_bounded": False,
        },
        "new_energy_coefficient_selected": False, "angular_term_added_to_saved_energy": False,
        "normal_equation_closed": False, "physical_prediction": False,
    }
