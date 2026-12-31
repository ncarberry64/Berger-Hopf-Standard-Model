"""Moment constraints for positive averages of a shared exposure, no inferred pulse law."""
from fractions import Fraction as Q

from .phase_bounds import Ball, box, check, exp_negative


def _sharp(e, mu):
    """Bracket x=exp(-r) for the two-point extremizer, then its exposure and weight."""
    ratio = (1-e)/(1-mu)
    check(1 < ratio < Q(18, 5) and e**5 > mu**18, "strictly feasible mixture required")
    lo, hi = Q(0), Q(1)
    for _ in range(96):
        x = (lo+hi)/2
        if 1-x**18 < ratio*(1-x**5):
            lo = x
        else:
            hi = x
    check(Q(9, 10) < lo < hi < 1, "outside short logarithm range")
    # -log(x)=sum (1-x)^j/j. Bound the omitted tail by a geometric series.
    d = Ball(1-hi, 1-lo)
    power = box(1)
    peak = box(0)
    for j in range(1, 25):
        power *= d
        peak += power/j
    peak += Ball(0, d.hi**25/(25*lo))
    weight = (1-mu)/Ball(1-hi**5, 1-lo**5)
    check(0 < weight.lo <= weight.hi < 1, "extremal weights")
    return Ball(lo, hi), peak.coarse(), weight.coarse()


def _bounds(**items):
    return {key: box(value).decimal(18) for key, value in items.items()}


def audit(family, reference, eta):
    """Use Operation Muon ratios as comparisons only. Eta is the historical convention."""
    check(family["slots"] == [[0, 0], [5, 2], [9, 3]], "retained family order")
    check(reference["inputs_to_projection"] is False, "hold out mass data")
    historical = Q(str(eta))
    check(historical > 0, "positive historical exposure")
    base_e, base_mu = exp_negative(18*historical), exp_negative(5*historical)
    c = Q(18, 5)**2
    e, mu = (Q(reference[key])/Q(family[key]) for key in ("e_tau", "mu_tau"))
    check(0 < e < mu < 1, "positive ordered target factors")
    de, dm = e-base_e, mu-base_mu
    excess = de-c*dm
    check(dm.lo > 0 and excess.lo > 0, "historical Jensen gap changed")
    x, peak, weight = _sharp(e, mu)
    minimum = peak*weight
    check(minimum.lo > historical, "mean bound changed")
    # For rho>=2, N_e/N_mu<=3. Jensen then forces e>=mu^3.
    deficit = mu**3-e
    check(deficit > 0, "anisotropic exclusion changed")
    return {
        "status": "conditional moment bounds on the saved ratios",
        "assumptions": [
            "common probability weights, nonnegative finite exposures, tau cost zero",
            "multiplicative factors averaged before mass ratios, no phase interference",
            "historical mean and free mean use q_H^2+j^2, last test uses q_H^2+rho*j^2",
        ],
        "empirical_reference": "Operation Muon post-comparison ratios divided by tree ratios",
        "target": _bounds(e=e, mu=mu),
        "historical_mean": _bounds(
            exposure=historical, constant_e=base_e, constant_mu=base_mu,
            gap_ratio=de/dm, gap_ratio_ceiling=c,
            e_upper_if_mu_exact=e-excess,
            e_relative_error_floor_if_mu_exact=excess/e,
            max_relative_error_floor=excess/(e+c*mu)),
        "free_mean": _bounds(
            exp_minus_peak=x, minimum_peak=peak, extremal_weight_at_peak=weight,
            minimum_mean=minimum, minimum_mean_over_historical=minimum/historical,
            minimum_peak_over_historical=peak/historical),
        "rho_at_least_two": _bounds(
            e_lower_if_mu_exact=mu**3, e_relative_error_floor_if_mu_exact=deficit/e,
            max_relative_error_floor=deficit/(e+3*mu**3)),
        "physical_prediction": False,
        "exposure_law_derived": False,
    }
