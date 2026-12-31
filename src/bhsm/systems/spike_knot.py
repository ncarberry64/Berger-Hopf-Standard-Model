"""Which extra current preserves the saved inverse field and winding together?"""
from fractions import Fraction as Q
from math import factorial

from .gap_metric import require

SIGMA = Q("1.01")
D, C, B = Q(".999999"), Q(".540303"), Q(".841469")


def free_bounds():
    """Check the dipole d, d cos(omega), and d omega sin(omega) inequalities."""
    mu = Q(".00045")
    low = (1-mu**2)*(1-(mu/30)**2)
    delta = mu**2/4
    cosine_upper = sum(Q((-1)**i, factorial(2*i)) for i in range(7))
    sine_lower = sum(Q((-1)**i, factorial(2*i+1)) for i in range(6))
    require(low > D and cosine_upper+delta < C
            and low*(1-delta)*(sine_lower-delta) > B, "saved free comparison")


def error_bounds(leg):
    """Supremum bounds from the saved per-leg lifted polynomial norm."""
    require(0 < leg <= Q(".00020"), "inverse leg error")
    # Four differences of current bilinears, two cross terms and a square.
    error = (20+12*leg)*leg
    require(error < Q(".00402"), "current error")
    # n/sigma**n is largest at n=100 and 101 by successive ratios.
    require(100/SIGMA**100 < 37, "one angular derivative")
    return error, (2+3*37)*error


def two_routes(w):
    """Local factorization of the leading v-flat in ambient (u,x,y,z) axes.

    Return the two weighted one-forms as tuples in the embedding coordinates.
    Pull back to the unit sphere before comparison. No physical weights inferred.
    """
    u, x, y, z = w
    a, b = u*u+z*z, x*x+y*y
    require(a > 0 and b > 0, "angular patch")
    # a d(z/a) and -2 u b d(arg(u+i z) + arg(x+i y)).
    return ((-2*u*z/a, 0, 0, 1-2*z*z/a),
            (2*u*b*z/a, 2*u*y, -2*u*x, -2*u*u*b/a))


def audit(redistribution):
    """Read the existing inverse theorem once. No orbit integration or new law."""
    prior = redistribution["results"]["inverse_current"]
    require(prior["first_sufficient_harmonic"] == 12
            and prior["transverse_amplitude_abs_at_most"] == "1/2"
            and prior["time_closed"] == ["0", "1"]
            and prior["abs_s_at_most"] == "mu0/30"
            and prior["field_returns"] and prior["relative_degree_throughout_inverse_test"] == -1
            and not prior["extra_current_supplied_by_parent"] and not prior["complete_recovery"],
            "inverse winding example")
    free_bounds()
    r, c = error_bounds(Q(prior["all_legs_analytic_error_below"]))
    require(Q(".817")**2 > Q(2, 3)
            and 8*B/3-Q(".817")*r > Q("2.24")
            and 8*(D-C)/3-Q(".817")*r > Q("1.22"), "signed projections")
    # |v| >= 1/8. Divide the product error by |v|^2 and use 1/|v| <= 8.
    margin = 32*B**2-8*((4+8*r)*c+16*r)
    require(margin > 7 and c < Q(".455"), "pointwise twist sign")
    require(Q(".99")**2 < 1-Q(1, 64)
            and 4/(3*Q("3.14")*Q(".99")*8**3) < Q(".001"), "coverage")
    return {
        "scope": "necessary extra electric current for the saved inverse winding family only",
        "assumptions": [
            "fixed angular frame on the unit comparison sphere and conformal interval [0,1]",
            "saved four-leg breathing preparation and prescribed Maxwell return, n >= 12",
            "same aligned neutral response, per-leg analytic norm and current convention",
            "the local obstruction tests direct identification with a scalar weighted gradient",
        ],
        "endpoint_h_projection_above": "2.24",
        "integrated_h_projection_above": "1.22",
        "endpoint_current_error_below": "0.00402",
        "endpoint_curl_error_below": "0.455",
        "abs_v_at_least": "1/8",
        "twist_per_v_squared_below": "-7",
        "normalized_coverage_above": "0.999",
        "one_locally_potential_route_sufficient": False,
        "two_route_factorization_of_leading_term_only": True,
        "physical_transfer_derived": False,
        "winding_alone_implies_this_target": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
