"""Global scalar-potential representations of an intrinsic oriented texture."""
from fractions import Fraction as Q

import numpy as np

from .gap_metric import require
from .spike_knot import B, C, D


def point(w):
    """Unit quaternion in the saved angular chart, never a core coordinate."""
    w = np.asarray(w, dtype=float)
    require(w.shape == (4,) and abs(w@w-1) < 1.e-11, "unit sphere point")
    return w


def texture(w):
    """Pauli vector of W-dagger applied to the first constant column."""
    u, x, y, z = point(w)
    return np.array([2*(u*y+z*x), 2*(-u*x+z*y), 2*(u*u+z*z)-1])


def three_paths(w, amplitude=1., longitudinal=0.):
    """Positive coefficients and global potentials for amplitude*v + longitudinal*g."""
    u, x, y, z = point(w)
    require(np.isfinite([amplitude, longitudinal]).all(), "finite modal inputs")
    a, b = 2*u*y+6*z*x, -2*u*x+6*z*y
    phi = (2*(u*u+z*z)-1)*z
    # This shift of exact differentials cancels. It is a representation choice.
    c = np.hypot(3*amplitude, 1.)
    weights = np.array([1., c+amplitude*a, c+amplitude*b])
    potentials = np.array([amplitude*phi-longitudinal*z-c*(x+y), x, y])
    return weights, potentials


def four_paths(w, coefficient, correction, rotations):
    """Positive paths for coefficient.dX + correction.dw at a point.

    rotations[i] is (X_i partial_u - u partial_i) correction[0].
    A global C must be used if these are to be gradients on the whole chart.
    Here C is fixed using the endpoint bounds on the saved current.
    """
    w = point(w)
    n, r, rot = [np.asarray(v, dtype=float) for v in (coefficient, correction, rotations)]
    require(n.shape == (3,) and r.shape == (4,) and rot.shape == (3,), "path lift")
    coeff = n+r[1:]+rot
    require(np.linalg.norm(coeff) < 5., "endpoint shift allowance")
    return np.r_[1., 5.+coeff], np.r_[w[0]*r[0]-5*w[1:].sum(), w[1:]]


def contrast(err, derivative):
    """Bound positive twist in both polar caps and the total negative twist."""
    require(0 <= err <= Q(".00402") and 0 <= derivative <= Q(".455"), "error envelope")
    # Upper envelope on the signed twist as a function of p = |v|.
    a, b, c = err*derivative, 4*derivative+16*err, 32*B**2
    s = Q(".0842")
    require(c*s-a/s >= b and Q(".996")**2 < 1-s*s, "cap polynomial")
    positive = 4/(Q("3.14")*Q(".996"))*((a/s)*s**4/12+c*s**5/20)
    # Self-adjointness of curl moves the derivative to the leading term.
    require(Q("2.45")**2 > 6, "leading curl norm")
    negative = c-8*Q("2.45")*err-a
    require(positive < Q(".00000625") and negative > Q("22.57")
            and negative > 1900**2*positive, "two-route contrast")
    return positive, negative


def mean_bounds(err, derivative):
    """Bounds on the cycle mean and on longitudinal trials after launch."""
    mu = Q(".00045")
    omega = 1-mu**2/4
    early = 4*D*omega*(omega/100-Q(1, 6*100**3))
    require(early > Q(".0399") and 4*(D-C) > 1, "time envelope")
    require(2*early > Q("2.45")*err, "decreasing twist bound")

    def upper(a):
        return -2*a*a+2*Q("2.45")*a*err+err*derivative

    cycle, longitudinal = upper(4*(D-C)), upper(early)
    require(cycle < Q("-6.72") and longitudinal < Q("-.00056"), "twist over time")
    return cycle, longitudinal


def audit(spikes, redistribution):
    """Apply only to the original inverse example on the closed unit sphere."""
    target = spikes["results"]["knot"]
    inv = redistribution["results"]["inverse_current"]
    require(inv["relative_degree_throughout_inverse_test"] == -1
            and inv["field_returns"] and inv["time_closed"] == ["0", "1"]
            and inv["first_sufficient_harmonic"] == 12
            and Q(inv["all_legs_analytic_error_below"]) <= Q(".00020")
            and target["two_route_factorization_of_leading_term_only"]
            and not target["winding_alone_implies_this_target"], "prior inverse family")
    r = Q(target["endpoint_current_error_below"])
    contrast(r, Q(target["endpoint_curl_error_below"]))
    mean_bounds(r, Q(target["endpoint_curl_error_below"]))
    # Each |R_i| <= 39r for the ambient coefficient correction.
    require(3*(39*r)**2 < Q(".28")**2 and 4*B-Q(".28") > 3, "nonvanishing lift")
    return dict(
        scope="global spacetime-side representation of the saved inverse current",
        assumptions=["smooth single-valued real potentials on the closed comparison sphere",
                     "saved angular chart and signed frame orientation",
                     "positive weights describe a decomposition, not an action or occupancy"],
        leading_unit_texture_hopf_number=-1, leading_current_mean_twist=-2,
        reflected_unit_texture_hopf_number=1, current_negation_reverses_twist=False,
        leading_minimum_global_weighted_gradients=3,
        cycle_mean_twist_below="-6.72",
        longitudinal_mean_twist_below_from_one_percent="-.00056",
        endpoint_mean_twist_below="-22.57", endpoint_mean_positive_twist_below=".00000625",
        two_positive_weights_sum_contrast_above=1900,
        endpoint_positive_gradient_count_sufficient=4,
        chosen_coefficient_correction_norm_below=".28",
        current_decomposition_selects_physical_streams=False,
        new_induction_law_derived=False, physical_prediction=False,
        empirical_reference=None, relative_error=None)
