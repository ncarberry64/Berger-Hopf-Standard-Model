"""Two real scalar channels with the moving parent re-equilibrated after feedback."""
from math import sqrt

import numpy as np
from scipy.optimize import brentq

from .gap_metric import require


def solve(source, x, vertex, compliance):
    """Static optical branch with one compensated occupation on a matched parent."""
    g = np.asarray(compliance, dtype=float)
    v = np.asarray(vertex, dtype=float)
    require(0 < x <= 1.501 and g.shape == (2, 2) and v.shape == (2,)
            and np.array_equal(g, g.T) and np.linalg.eigvalsh(g)[0] >= 0, "positive return")
    gain = v@g@v
    y = brentq(lambda z: z*(1+gain*source.solve(z))-x, 0., x, xtol=1.e-15)
    force = y*source.solve(y)
    field = -force*(g@v)
    require(abs(y-x-v@field) < 1.e-10, "stationary backreaction")
    return dict(adjusted=y, response=field.tolist(), scalar_source=force,
                stored=.5*gain*force**2, gain=gain)


def center_bounds(e, m, a, b, limits):
    """Cover every common tau suppression. The ratio bounds are fractional linear."""
    low, high = limits["full_bounds"]
    l, h = limits["light_bounds"]
    w = (m-e)/(1-e)
    bounds = []
    for z in (0., 1.):
        first, second = (a-z)/h, (a-z)/l
        least, most = (b-z)/h, (b-z)/l
        require(first > max(most, (1-z)/low), "electron compliance must be greatest")
        bounds.extend([(first-(1-z)/low)/(second-least),
                       (second-(1-z)/high)/(first-most)])
    require(0 < min(bounds) <= max(bounds) < 1/w, "two secant constraints")

    def center(r):
        return (1+e-w*r*(e+m))/(2*(1-w*r))

    return [center(min(bounds)), center(max(bounds))]


def scale_bounds(w, a, b, limits):
    """Use the triangle on the two images of the endpoint vertices."""
    low, high = limits["full_bounds"]
    l, h = limits["light_bounds"]

    def margin(z, num, den, last):
        return (sqrt((b-z)*num/((a-z)*den)) +
                w*sqrt((1-z)*num/((a-z)*last))-(1-w))

    # Direct brackets on the allowed scale. No action is solved at empirical inputs.
    small, large = .920, .922
    lower = margin(small, l, h, high)
    upper = margin(large, h, l, low)
    other = (1-w+w*sqrt((1-small)*l/((a-small)*high)))-sqrt(b*h/(a*l))
    require(a > b > 1 and lower > 0 and upper < 0 and other > 0, "scale separation")
    return dict(algebraic_compatibility_through=small, excluded_from=large,
                lower_margin_at_small=lower, upper_margin_at_large=upper,
                opposite_triangle_margin=other, required_tau_decrease_above=1-large)


def historical(w, a, b, limits):
    """The alternate inputs would need concavity of a positive quadratic."""
    low, _ = limits["full_bounds"]
    l, h = limits["light_bounds"]

    def gap(z):
        return (b-z)/h-(1-w)*(a-z)/l-w*(1-z)/low

    require(0 < a < b < 1, "historical factor order")
    minimum = min(gap(0), gap(a))
    require(minimum > 0, "convexity exclusion")
    # If both ratios are within epsilon, R_e <= a/(1-epsilon) and R_mu >= b/(1+epsilon).
    # Minimize the affine test over z in [0,a/(1-epsilon)].
    eps = .0004
    ae, bm = a/(1-eps), b/(1+eps)
    test = min((bm-z)/h-(1-w)*(ae-z)/l-w*(1-z)/low for z in (0., ae))
    require(test > 0 and ae < bm, "robust alternate exclusion")
    return dict(minimum_convexity_violation=minimum,
                max_relative_error_greater_than=eps, margin_with_errors=test)


def audit(family, reference, stationary, limits, old, intrinsic, archive, centers):
    """Check all positive static matrices at once. No calibration against targets."""
    e, m = float(family["e_tau"]), float(family["mu_tau"])
    w = (m-e)/(1-e)
    require(0 < e < m < 1 and stationary["cases"]["tau"]["x"] <= 1.501
            and stationary["cases"]["mu"]["x"] < .1, "light mass range")
    require(not intrinsic["measured_lepton_mass_used"] and not old["derived"] and
            old["candidate_only"], "independent spectra")
    tau = 1000*intrinsic["eigenvalues_GeV_heavy_middle_light"][0]
    # The branch energy is nondecreasing. At zero input it is within 2*x_e
    # of the saved electron. The tested free scalar adjustment can only lower it.
    bottom = stationary["cases"]["e"]["total"]-2*stationary["cases"]["e"]["x"]-1.e-7
    ceiling = (stationary["cases"]["mu"]["total"]+1.e-7)/bottom
    require(bottom > 0 and not reference["inputs_to_projection"], "comparison only")
    pe, pm = float(reference["e_tau"]), float(reference["mu_tau"])
    for name, target in (("e", pe), ("mu", pm)):
        require(archive[name]["unit"] == archive["tau"]["unit"] == "MeV"
                and abs(archive[name]["value"]/archive["tau"]["value"]-target) < 1.e-15,
                "same historical comparison in both conventions")
    a, b = e/pe, m/pm
    centers_needed = center_bounds(e, m, a, b, limits)
    scale = scale_bounds(w, a, b, limits)
    fixed = archive["tau"]["value"]
    tau_upper = tau*scale["excluded_from"]
    low, _ = limits["full_bounds"]
    _, high = limits["light_bounds"]
    # At a center below 1/2, g_e <= g_tau so the final e/tau ratio is >= e*low/high.
    return dict(status="conditional static scalar reaction, separate matched parents",
                assumptions=["same positive quadratic compliance in normalized vertex coordinates",
                             "finite meridian, no extra stiffness from a duplicated gauge term",
                             "one compensated occupation at a time, canonical local kinetic term",
                             "calibrated tree tau only in the absolute comparison"],
                empirical_reference=dict(e_tau=pe, mu_tau=pm, tau_MeV=fixed),
                starting_ratios=[e, m], starting_tau_MeV=tau,
                vertex_weight=w, necessary_center=centers_needed, centers=centers,
                centers_compatible={k: bool(centers_needed[0] <= v <= centers_needed[1])
                                    for k, v in centers.items()},
                e_tau_relative_error_floor_at_low_center=e*low/(pe*high)-1,
                tree_scale=scale, absolute_tau_ceiling_if_ratios_match_MeV=tau_upper,
                absolute_relative_error_floor_if_ratios_match=1-tau_upper/fixed,
                whole_energy_mu_e_ceiling=ceiling,
                whole_energy_mu_e_relative_error_floor=1-ceiling*pe/pm,
                historical=historical(w, old["e_tau_prediction"]/pe,
                                      old["mu_tau_prediction"]/pm, limits),
                physical_prediction=False, absolute_scale_derived=False)
