"""Conditional kinetic normalization tests, with both saved scalar vertex directions."""
from math import acosh, exp, isfinite, log, sqrt

from .gap_metric import require


def _num(x):
    require(isfinite(x), "nonfinite kinetic comparison")
    return float(f"{x:.12g}")


def _pair(source):
    e, m = (float(source[name]) for name in ("e_tau", "mu_tau"))
    require(0 < e < m < 1, "ordered positive ratios to tau")
    return e, m


def _weight(ratios):
    e, m = ratios
    return (m-e)/(1-e)


def _forward(family, eta):
    """Freeze the two input spectra before reading any comparison ratios."""
    require(family["slots"] == [[0, 0], [5, 2], [9, 3]], "Operation Muon family order")
    require(isfinite(eta) and eta >= 0, "finite nonnegative archived exponent")
    tree = _pair(family)
    costs = [(k-2*j)**2+j*j for k, j in reversed(family["slots"])]
    old = tuple(t*exp(-eta*n) for t, n in zip(tree, costs[:2]))
    require(0 < old[0] < old[1] < 1, "ordered diagnostic ratios")
    return tree, old


def _central(de, dm, ze, zm):
    """Positive universal left and right kernels imply increasing convex squared gain."""
    slope_1 = (dm*dm-de*de)/(zm-ze)
    slope_2 = (1-dm*dm)/(1-zm)
    return dict(secants=[_num(slope_1), _num(slope_2)],
                monotone_convex_possible=0 <= slope_1 <= slope_2)


def one_leg_ceiling(a, b, c, d):
    """Endpoint-conditioned bound for the square root of one chiral contraction.

    a,b include the two vertex weights. c,d are successive squared-energy gaps.
    """
    require(min(a, b, c, d) > 0 and isfinite(a+b+c+d), "positive endpoint data")
    if a*c <= b*d:
        return a+b
    # Write (d*(1+c*u)+c*(1-d*u))/(c+d)=1. Cauchy is sharp at the interior root.
    return sqrt((c+d)*(a*a/d+b*b/c))


def _gap_test(a, b, dm, ze, zm):
    """Weaker one-leg test retaining only the directional tau inequality."""
    c = zm-ze
    needed = (max(0., sqrt(dm)-b)/a)**2
    return dict(growth_ceiling_at_tau_gap=_num((1-ze)/(1-zm)),
                growth_required_at_least=_num(needed),
                gap_ceiling_if_tau_direction_bounded=(
                    _num(zm+c/(needed-1)) if needed > 1 else None))


def _interference(de, dm, e, m, weight):
    """Allow every positive matrix measure, including coherent cross terms."""
    a, b = (1-weight)*sqrt(de), weight
    ze, zm = e*e, m*m
    c, d = zm-ze, 1-zm
    limit = one_leg_ceiling(a, b, c, d)**2
    # A static positive Gram form ranges over the entire interval by varying an angle.
    static = (a-b)**2 <= dm <= (a+b)**2
    # For an unknown actual muon ratio <= pivot, the correlated ceiling is constant.
    pivot = sqrt((b+a*ze)/(a+b))
    mass_floor = min(pivot, m*dm/(a+b)**2)
    # Unequal L and R: d_eL=d_e exp(2r), d_eR=d_e exp(-2r) after division by tau.
    # Either one leg leaves the endpoint regime or both obey the cosh bound.
    r = 0.
    if a*c < b*d and dm > (a+b)**2:
        r = min(log((b*d)/(a*c)), acosh(max(1., (dm-a*a-b*b)/(2*a*b))))
    return dict(vertex_weight=_num(weight), static_gram_possible=static,
                equal_legs_mu_ceiling=_num(limit), equal_legs_upper_test_passes=dm <= limit,
                equal_legs_mu_tau_floor_if_e_fixed=_num(mass_floor),
                equal_legs_mu_relative_error_floor_if_e_fixed=_num(max(0., mass_floor/m-1)),
                unequal_legs_lr_ratio_contrast_floor=_num(exp(4*r)),
                low_frequency_endpoint_regime_through=_num(pivot),
                weaker_gap_test=_gap_test(a, b, dm, ze, zm))


def _comparison(spectrum, reference, weight):
    e, m = reference
    de, dm = spectrum[0]/e, spectrum[1]/m
    return dict(required_kinetic_ratios=[_num(de), _num(dm), 1.],
                relative_error_before_response=[_num(de-1), _num(dm-1)],
                universal=_central(de, dm, e*e, m*m),
                two_vertices=_interference(de, dm, e, m, weight))


def audit(family, reference, eta):
    """Use held-out targets only to test necessary inequalities, never to set a kernel."""
    tree, old = _forward(family, eta)
    weight = _weight(tree)
    inputs = dict(tree=list(map(_num, tree)), historical=list(map(_num, old)),
                  historical_eta=_num(eta), intrinsic_vertex_weight=_num(weight))
    require(not reference.get("inputs_to_projection", False), "held-out comparison only")
    target = _pair(reference)
    cases = dict(tree=_comparison(tree, target, weight),
                 historical=_comparison(old, target, weight))
    # Sensitivity only. The original action vertices are frozen in the two main rows.
    cases["historical"]["also_screen_vertices"] = _interference(
        old[0]/target[0], old[1]/target[1], *target, _weight(old))
    return dict(status="conditional kinetic inequalities on saved ratios",
                assumptions=["ordered stable poles, no chirality-changing mass correction",
                             "common positive matrix spectral measure per chirality above tau",
                             "affine identity and intrinsic Yukawa legs with arbitrary interference",
                             "historical 8/9 diagnostic only, no choice of kernel or fitted exponent"],
                order="electron/tau, muon/tau, then tau/tau where shown",
                before_comparison=inputs,
                empirical_reference=dict(source="Operation Muon post-comparison",
                                         ratios=list(map(_num, target))),
                after_comparison=cases, relative_error=None, physical_prediction=False)
