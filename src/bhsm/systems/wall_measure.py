"""Normalized eta-bound wall-mode comparison on frozen reflected caps.

x is angular depth from the common equator, 0 <= x <= pi/2. Both identical
sides together have unit charge weight. No extra copy of the M4 lepton
action or a new normal regulator is assumed. See docs/wall_measure.md.
"""
from fractions import Fraction as Q

import mpmath as mp

from .phase_bounds import check, val


def _measures(x):
    x = mp.mpf(x)
    pole = mp.pi/2
    # mp.quad evaluates nodes with 20 guard bits. Its caller's rounded upper
    # endpoint can lie above the more precise pi/2 by a fraction of one ulp.
    if x > pole and mp.mp.prec > 53:
        with mp.workprec(mp.mp.prec-20):
            if +x == mp.pi/2:
                x = pole
    check(0 <= x <= pole, "angular depth outside the cap")
    # Avoid subtracting nearly equal numbers in 1 - sin(x) at the pole.
    r = mp.mpf(0) if x == pole else mp.cos(x)
    b = 2*r/((mp.pi-2)*(1+mp.sin(x)))
    return r*b, b


def p(x):
    """Probability P per dx, summed over the two reflected sides."""
    return _measures(x)[0]


def spatial(x):
    """Weight P/cos(x) for an angular covector at unit relative lapse."""
    return _measures(x)[1]


def endpoint(alpha):
    """Pure power P ~ rho^alpha, rho the angle from the pole, nonzero coefficient."""
    alpha = val(alpha)
    check(alpha > -1, "probability must be integrable")
    return {
        "probability_power": str(alpha),
        "spatial_load_power": str(alpha-1),
        "potential_dual_integrand_power": str(2*alpha-4),
        "acceleration_norm_integrand_power": str(2*alpha-6),
        "in_form_dual": alpha > Q(3, 2),
        "acceleration_in_kinetic_space": alpha > Q(5, 2),
    }


def energy_slope(force=1, z0=1):
    """Leading conformal energy per conformal time, step force * spatial(x).

    The combined kinetic density is z0 * Lambda * cos(x). Return a one-sided
    slope of the stored energy, not an instantaneous pointwise field power.
    """
    force, z0 = mp.mpf(force), mp.mpf(z0)
    check(mp.isfinite(force) and mp.isfinite(z0) and z0 > 0, "finite load and positive inertia")
    pole_factor = 3*mp.pi**3/(128*(mp.pi-2)**2)
    return force**2*pole_factor/z0


def cone_profile(y):
    """Half-line solution v(t,rho)=t*f(rho/t) for the transformed unit 1/rho load."""
    y = mp.mpf(y)
    check(mp.isfinite(y) and y >= 0, "nonnegative finite cone coordinate required")
    if y == 1:
        return mp.mpf(1)/4
    if y > 1:
        r = 1/y
        return r/2-r*r*cone_profile(r)
    if y >= mp.mpf("0.5"):
        return (y-(1-y*y)*mp.atanh(y))/(4*y*y)
    # Series avoids cancellation of the linear terms near the pole.
    j = 1
    value = term = y/6
    while True:
        term *= y*y*j/(j+4)
        if value+term == value:
            return value
        value += term
        j += 2


def audit():
    """Frozen comparison. Return analytic coefficients in dimensionless test units."""
    with mp.workdps(46):
        d = 1/(mp.pi-2)
        c = 8/(3*mp.pi)
        mean, second = 2*d*mp.log(2), 2*d
        variance = second-mean**2
        check(mean > 1 and variance > 0, "lost normal-mode leakage")
        # The half-line spectral transform has constant amplitude sqrt(2/pi)*pi/4.
        slope = (d*d/c)*(2/mp.pi)*(mp.pi/4)**2*mp.pi/2
        check(mp.almosteq(slope, energy_slope()), "pole energy coefficient")
        coefficients = {
            "angle_normalizer_integral_sin_squared_chi": (mp.pi-2)/8,
            "signed_density_derivative_jump": -2*d,
            "spatial_to_temporal": mean,
            "second_spatial_moment": second,
            "omitted_normal_component_norm": mp.sqrt(variance),
            "omitted_fraction_of_squared_norm": variance/second,
            "gauge_kinetic_rho4": c,
            "spatial_force_rho1": d,
            "static_potential_inverse_rho": d/(6*c),
            "trace_quadratic_coefficient": spatial(0)/2,
            "conformal_energy_right_slope": slope,
            "electric_right_slope": slope/2,
            "potential_right_slope": slope/2,
        }
        return {
            "scope": "conditional eta-bound Dirac projection and frozen coexact step response",
            "assumptions": ["identical reflected cap probabilities, unit total charge weight",
                            "round metric, unit relative lapse, no normal shift",
                            "one coexact mode, empty data, combined Z0=1 and step force F=1"],
            "charge_weight": "2(1-sin x)/(pi-2)",
            "spatial_weight": "P/cos x",
            "charge_integral": "1", "per_side_integral": "1/2",
            "endpoint": endpoint(2),
            "coefficients": {k: mp.nstr(v, 24) for k, v in coefficients.items()},
            "normal_mode_invariant_under_spatial_multiplier": False,
            "smooth_even_wall_density": False,
            "selected_intrinsic_to_parent_map": False,
            "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        }
