"""Section charge and the metric response in the protected-field comparison."""
from fractions import Fraction as Q

import numpy as np

from .gap_metric import require
from .spike_knot import B, C, D

PI_LO, PI_HI = Q("3.14159"), Q(22, 7)


def section(u, t, rate, drive):
    """Local extra current toward increasing t on a cut, free-leg approximation.

    u is cos of the polar angle on the unit two-sphere at level t.
    rate = d omega sin(omega tau), drive = d Omega sin(Omega tau).
    Returns the local normal value before averaging over u, excluding the
    transverse part of the prescribed field, which integrates to zero.
    """
    require(abs(t) < 1 and np.all(abs(u) <= 1), "regular latitude")
    return 4*(1-t*t)**.5*(rate*(1-2*u*u)-drive/3)


def demands(n, error):
    """Strict rational margins for the inverse family's current on t=0."""
    require(type(n) is int and n >= 12 and 0 <= error <= Q(".00402"),
            "saved inverse regime")
    # At the first quarter of the fast harmonic the leg rate is <= time.
    first = 8*PI_LO*n*D/3-Q(1, 3*n)-error
    endpoint = 4*B/3-error
    net = 4*(D-C)/3-error
    gross = 16*n*D/3-Q(2, 3)-error
    require(first > Q("100.49") and endpoint > Q("1.1179")
            and net > Q(".6089") and gross > Q("63.32"), "cut bounds")
    return first, endpoint, net, gross


def capacity(share):
    """Necessary peak speed-weighted source density on any active subset."""
    require(0 < share <= 1, "positive open area fraction")
    return Q("100.49")/share


def inventory_bounds(n, error):
    """Extra unsigned charge on the unit sphere, with causal normal currents."""
    require(type(n) is int and n >= 12 and 0 <= error <= Q(".00402"), "inventory range")
    # Lower bound for every polarization. Keep pi exact in the leading term.
    lower = 64*n*D/9-8/(9*n*PI_LO)-error
    # Sufficient kinematic construction for zero transverse amplitude only.
    buffer = Q("4.01")
    require(4+2*error < buffer, "density and current allowance")
    upper = Q(64*n, 9)+4/(n*PI_LO**2)+buffer
    require(lower > Q("85.30") and (n != 12 or upper < Q("89.38")),
            "signed carrier inventory")
    return lower, upper


def counterstreams(total_density, total_current, stock):
    """Kinematic split of one *extra* conserved source on the comparison slice."""
    j = np.asarray(total_current, dtype=float)
    require(j.shape == (3,) and stock > abs(total_density)+np.linalg.norm(j),
            "insufficient local signed carriers for symmetric split")
    return tuple(((stock+sign*total_density)/2, sign*j/2) for sign in (1, -1))


def audit(redistribution, knot):
    prior = redistribution["results"]["inverse_current"]
    n = prior["first_sufficient_harmonic"]
    require(prior["field_returns"] and not prior["complete_recovery"]
            and knot["endpoint_h_projection_above"] == "2.24", "inverse target")
    error = Q(knot["endpoint_current_error_below"])
    demands(n, error)
    inventory_bounds(n, error)
    # W=h+4g/3=v+g is a separate smooth test, independent of the cut.
    moment = 4*B-2*error
    require(moment > Q("3.3578") and moment-PI_HI > Q(".2149")
            and moment/PI_HI > Q("1.068"), "shift moment")
    return dict(
        scope="necessary conditions for reproducing the retained returning displacement",
        assumptions=["unit comparison sphere and conformal lapse, t=-w3 is a position",
                     "area mean at t=0, positive normal toward increasing t",
                     "fixed four-leg current envelope, total charge and field history",
                     "regular motion and no uncounted edge current on the closed cut"],
        first_harmonic=n, first_negative_before_or_at="1/48",
        first_negative_magnitude_above="100.49", endpoint_positive_above="1.1179",
        signed_integral_above="0.6089", absolute_integral_above="63.32",
        extra_unsigned_charge_mean_above="85.30",
        no_transverse_n12_kinematic_stock_mean_below="89.38",
        stock_supplied_by_action=False, full_state_restored=False,
        section_capacity_required={str(q): str(capacity(q)) for q in (Q(1), Q(1, 2), Q(1, 4))},
        shift_moment_required_above="3.3578", shift_only_timelike_line_bound="pi",
        shift_moment_shortfall_above="0.2149",
        regular_shift_alone_sufficient_on_closed_cut=False,
        area_fraction_inferred_from_planar_flux=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
