"""One intrinsic current for all three leptonic decays and crossed collisions.

Rates in this module are conditional, dimensionless local contact results.
See docs/weak_rates.md for spin, state and phase space conventions.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from math import isclose, pi

from bhsm.interface.universal_decay_collision import (
    integrate_two_to_two_cross_section,
    three_body_decay_width,
)
from .gap_metric import require


def _dec(q):
    return Decimal(q.numerator)/Decimal(q.denominator)


def show(x):
    return format(x, ".12g")


def inputs(baseline, matching):
    family = baseline["results"]["family"]
    data = family["kernel"]["inputs"]
    y = list(map(Q, data["Y"]))
    require(family["historical_charge_anchor"] is True and family["status"] == "conditional"
            and data["order"] == ["tau", "mu", "e"] and len(y) == 3
            and y == list(map(Q, family["kernel_Y_12_significant_digits"]))
            and 1 > y[0] > y[1] > y[2] > 0, "family preparation")
    row = matching["single"]
    p = Q(row["PL_pair_times_v2"])
    require(p == 2 and p*p == 8*Q(row["c_F_squared_times_v4"])
            and not matching["physical_prediction"] and not matching["scale_calibrated"],
            "charged-current normalization")
    return dict(zip(data["order"], y)), p


def pairs(weights):
    """Each downward charged channel, independent of naming order."""
    for h, big in weights.items():
        for l, small in weights.items():
            if big > small:
                yield h+"_"+l, big, small


def phase(r):
    """12 integral_r^1 (1-x)^2 (x-r)^2/x dx. Exact endpoints."""
    require(0 <= r <= 1, "squared mass ratio outside channel")
    if not r or r == 1:
        return Decimal(1-int(r))
    # Near threshold use 1/x=sum_n(1-x)^n. All terms are positive.
    with localcontext() as ctx:
        ctx.prec = 55
        r = _dec(r)
        if r > Decimal("0.8"):
            d = 1-r
            return sum(24*d**(n+5)/((n+3)*(n+4)*(n+5)) for n in range(90))
        return 1-8*r+8*r**3-r**4-12*r*r*r.ln()


def spin_average(pair, heavy2, light2, coefficient):
    """Heavy-light current pair. 'pair' is s12 in decay and s after crossing."""
    require(heavy2 > light2 >= 0 and pair >= light2, "invalid masses or pair")
    return 2*coefficient**2*abs(heavy2-pair)*(pair-light2)


def readout(yh, yl, p, u=Q(2)):
    """Use units M=1 and a fixed s/M^2 probe. No absolute calibration."""
    require(yh > yl > 0 and p > 0 and u > 1, "open crossed channel required")
    r = (yl/yh)**2
    c = p*yh*yh/2  # C M^2
    f = phase(r)
    w = float(c*c)*float(f)/(1536*pi**3)
    s = float(c*c*(u-1)**2/u)/(8*pi)
    # This checks the repository integrators separately from the antiderivative.
    # Small r leaves an integrable logarithmic contribution near the endpoint.
    a, b = float(r), float(c)
    numerical = three_body_decay_width(
        1., (a**0.5, 0., 0.), lambda x, _: spin_average(x, 1., a, b),
        invariant_quadrature_order=160,
        angular_quadrature_order=4,
    )
    cross = integrate_two_to_two_cross_section(
        float(u), (0., a**0.5), (1., 0.),
        lambda _: spin_average(float(u), 1., a, b), quadrature_order=6,
    )
    require(numerical.open_channel and cross.open_channel
            and isclose(w, numerical.width, rel_tol=1e-8)
            and isclose(s, cross.total_cross_section, rel_tol=1e-12),
            "integrated contact result")
    return {
        "r": str(r), "phase": show(f), "C_times_M_squared": str(c),
        "partial_width_over_M": show(w), "sigma_times_M_squared": show(s),
        "crossing_ratio": show(s/w),
        "width_quadrature_relative_error_below": "1e-8",
        "collision_quadrature_relative_error_below": "1e-12",
    }


def audit(baseline, matching):
    y, p = inputs(baseline, matching)
    channels = {key: readout(big, small, p) for key, big, small in pairs(y)}
    require(set(channels) == {"mu_e", "tau_e", "tau_mu"}, "charged channels")
    equal_parent = phase((y["mu"]/y["tau"])**2)/phase((y["e"]/y["tau"])**2)
    same_light = ((y["tau"]/y["mu"])**5
                  * Q(phase((y["e"]/y["tau"])**2))/Q(phase((y["e"]/y["mu"])**2)))
    return {
        "scope": "conditional local contact limit with canonical external legs",
        "assumptions": ["unpolarized charged lepton, massless distinct neutrino species",
                        "inclusive decay, incoming pure weak flavor in collision",
                        "tree level, freely propagating states in flat continuum"],
        "inputs_Y": {k: str(v) for k, v in y.items()},
        "historical_charge_anchor": True, "probe_s_over_M_squared": 2,
        "channels": channels, "tau_mu_over_tau_e_partial_width": show(equal_parent),
        "tau_e_over_mu_e_partial_width": show(_dec(same_light)),
        "physical_prediction": False, "total_width_derived": False,
        "empirical_reference": None, "relative_error": None,
    }
