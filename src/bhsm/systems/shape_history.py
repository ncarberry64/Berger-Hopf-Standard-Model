"""Post-comparison bounds on histories of an internal Berger shape."""
from fractions import Fraction as Q

from .phase_bounds import Ball, box, check, exp_negative, pi_enclosure


def _intervals(**entries):
    return {name: box(value).decimal(18) for name, value in entries.items()}


def _neglog(x):
    """Enclose -log(x) for the near-unit factors in this comparison."""
    d = (1-box(x)).coarse()
    check(0 <= d.lo <= d.hi < Q(1, 5), "log series domain")
    power, total = box(1), box(0)
    for i in range(1, 49):
        power = (power*d).coarse()
        total = (total+power/i).coarse()
    return (total+Ball(0, power.hi*d.hi/(49*(1-d.hi)))).coarse()


def _limits(h, coefficient, one_sided):
    """Attainable x at the largest and smallest log shape."""
    v = exp_negative(2*h)
    low = exp_negative(coefficient*(1-v)/v)
    high = box(1) if one_sided else (1/exp_negative(coefficient*(1-v))).coarse()
    return low, high


def _sharp(mu, electron, coefficient, one_sided):
    """Smallest support allowing both the first and ninth moments."""
    check(0 < mu**9 < electron < mu < 1, "ordered moment comparison")

    def above(h):
        low, high = _limits(h, coefficient, one_sided)
        if mu < low.lo:
            return False
        check(low.hi <= mu < high.lo, "resolve the first moment")
        # Chord minus the target, with the positive denominator cleared.
        gap = ((high-mu)*Ball(low.lo**9, low.hi**9)
               +(mu-low)*Ball(high.lo**9, high.hi**9)-electron*(high-low))
        check(gap.lo > 0 or gap.hi < 0, "resolve the chord")
        return gap.lo > 0

    a, b = Q(0), Q(1)
    check(above(b), "comparison outside the unit bracket")
    for _ in range(72):
        h = (a+b)/2
        if above(h):
            b = h
        else:
            a = h
    peak = Ball(a, b)
    low, high = _limits(peak, coefficient, one_sided)
    weight = (high-mu)/(high-low)
    check(0 < weight.lo <= weight.hi < 1, "positive endpoint weights")
    return _intervals(minimum_peak_abs_log_shape=peak, low_mu_factor=low,
                      high_mu_factor=high, weight_at_low_mu_factor=weight)


def _fixed_volume(loss_mu, loss_e, shape_squared):
    """Alternative dimensional width, static or averaging the logarithms of factors."""
    transverse = 1+(9*loss_mu-loss_e)/216
    axial = 1+(loss_mu-34*(transverse-1))/shape_squared
    check(min(transverse.lo, axial.lo) > 1, "two positive inverse-length changes")
    product = transverse*transverse*axial
    # The extreme history uses inverse transverse factors u and 1/u.
    s = (transverse+(transverse*transverse+4*(1+axial)).sqrt())/2
    u = (s+(s*s-4).sqrt())/2
    weight = (transverse-1/u)/(u-1/u)
    check(0 < weight.lo <= weight.hi < 1, "straddle the transverse mean")
    return dict(
        assumptions="fixed dimensional spectral width, A squared times C constant",
        static_compatible=False, one_sided_log_average_compatible=False,
        **_intervals(transverse_inverse_squared=transverse, axial_inverse_squared=axial,
                     static_inverse_squared_volume=product, static_required_volume=1/product.sqrt(),
                     minimum_peak_abs_log_shape=3*_neglog(1/u)/2,
                     weight_at_negative_log_shape=weight))


def audit(muon_record, shape):
    """Bound the required excursions after the saved projection, without choosing a law."""
    family, comparison = muon_record["family"], muon_record["post_comparison"]
    check(muon_record["measured_lepton_mass_input_to_projection"] is False
          and comparison["inputs_to_projection"] is False, "hold out mass comparisons")
    check(family["slots"] == [[0, 0], [5, 2], [9, 3]], "family order")
    a = Q(str(shape))
    check(a > 0 and a == Q(family["shape"]), "shape convention")
    mu, electron = (Q(comparison[key])/Q(family[key]) for key in ("mu_tau", "e_tau"))
    four_pi = 4*pi_enclosure()
    lm, le = four_pi*_neglog(mu), four_pi*_neglog(electron)
    coefficient = a*a/four_pi
    return dict(
        status="conditional support bounds using Operation Muon post-comparison only",
        empirical_reference="archived lepton ratios relative to the corresponding tree ratios",
        assumptions=["common nonnegative normalized weights for all three families",
                     "fixed labels, tau cost zero, no other dressing or phase interference",
                     "fixed normalized spectral width except in the separate fixed-volume test"],
        target=_intervals(mu=mu, electron=electron),
        fixed_width=dict(
            log_average=_intervals(electron_if_mu_exact=mu**9,
                                   electron_relative_shortfall=1-mu**9/electron),
            nonpositive_log_shape_compatible=False,
            mean_shape_squared_lower=_intervals(value=a*a+lm)["value"],
            two_sided=_sharp(mu, electron, coefficient, False),
            nonnegative_log_shape=_sharp(mu, electron, coefficient, True)),
        fixed_volume=_fixed_volume(lm, le, a*a),
        physical_prediction=False, history_selected=False, inputs_to_projection=False)
