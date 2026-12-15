"""Apply the recorded enclosure multiplier to a trial wall amplitude.

The historical normal mode, reflected companion and one final unit norm
are assumptions of this comparison. The recorded restriction alone is
one-sided. It neither reflects nor normalizes a state.
"""
from functools import lru_cache

import mpmath as mp

from bhsm.interface.ae4_current_c2_physical_enclosure_state_integration import (
    transport_composition_contract,
)

from . import wall_measure
from .phase_bounds import check


def carrier(x):
    """AE3 Lambda at angular depth x on the identity profile."""
    # Reuse the angular domain and endpoint handling of the underlying mode.
    if not wall_measure.p(x):
        return mp.mpf(0)
    x = mp.mpf(x)
    rho = mp.pi/2-x
    if rho < mp.mpf("0.1"):
        # delta = (rho - sin(2 rho)/2)/pi, evaluated without cancellation.
        delta = 2*rho**3*mp.hyp1f2(1, 2, mp.mpf("2.5"), -rho*rho)/(3*mp.pi)
        return 4*delta*(1-delta)
    return 1-((2*x+mp.sin(2*x))/mp.pi)**2


def _integral(fn):
    return mp.quad(lambda t: fn(t*mp.pi/2), [0, 1])*mp.pi/2


@lru_cache(maxsize=16)
def _norm(power, precision):
    # Keep the active precision in the cache key across independent audits.
    with mp.workprec(precision):
        return _integral(lambda x: wall_measure.p(x)*carrier(x)**power)


def normalization(power=2):
    """Combined squared norm Z2. Z1 is a different one-power control."""
    check(type(power) is int and power in (1, 2), "choose the density power 1 or 2")
    return _norm(power, mp.mp.prec)


def p(x):
    """Final charge measure per dx for the two equal reflected halves."""
    return wall_measure.p(x)*carrier(x)**2/normalization()


def spatial(x):
    """Final angular current measure per dx, before dividing by its integral."""
    return wall_measure.spatial(x)*carrier(x)**2/normalization()


@lru_cache(maxsize=128)
def _moment(j, precision):
    with mp.workprec(precision):
        norm = normalization()
        return _integral(lambda x: wall_measure.spatial(x)*carrier(x)**2*mp.cos(x)**(2*j))/norm


def moment(j):
    """Integral G_j of the spatial weight against cos(x)^(2j)."""
    check(type(j) is int and j >= 0, "nonnegative moment index required")
    return _moment(j, mp.mp.prec)


def moments(count):
    """Moments G_0 through G_(count-1) at the active mpmath precision."""
    check(type(count) is int and count > 0, "positive moment count required")
    return tuple(moment(j) for j in range(count))


def _slope(x):
    return -8*(2*x+mp.sin(2*x))*mp.cos(x)**2/mp.pi**2


def acceleration(x):
    """Frozen step b*/(Lambda cos x) at unit load and combined inertia."""
    return 2*carrier(x)/((mp.pi-2)*(1+mp.sin(x))*normalization())


def _form_density(x):
    lam = carrier(x)
    if not lam:
        return mp.mpf(0)
    z, s = mp.cos(x), 1+mp.sin(x)
    r = acceleration(x)
    dr = 2*(_slope(x)-lam*z/s)/((mp.pi-2)*s*normalization())
    return lam*z*dr**2+4*lam*r**2/z


def audit():
    """Report the state, mode defect and initial frozen field energy coefficients."""
    contract = transport_composition_contract()
    check(contract["enclosure_restriction"] == "P_D=multiplication_by_1_{sigma<0}"
          and contract["localization_weight"] == "L_sigma=multiplication_by_(1-4*sigma^2)",
          "changed enclosure transport contract")
    with mp.workdps(46):
        z1, z2 = normalization(1), normalization(2)
        g = moments(4)
        other = _integral(lambda x: wall_measure.spatial(x)*carrier(x))/z1
        omitted = _integral(lambda x: 2*carrier(x)**2/((mp.pi-2)*(1+mp.sin(x))))/z2-g[0]**2
        residual = _integral(lambda x: wall_measure.p(x)*_slope(x)**2)/z2
        gain = _integral(lambda x: spatial(x)*acceleration(x))
        form = _integral(_form_density)
        check(0 < z1**2 < z2 < z1 < 1 and 1 < g[0] < other and omitted > 0,
              "normalization, spatial order or variance")
        check(residual > 0 and gain > 0 and form > 0, "normal-mode or onset test")
        coeff = {
            "Z2": z2, "Z1": z1, "one_raw_restricted_half_norm_squared": z2/2,
            "surviving_historical_mode_fraction": z1**2/z2,
            "dimensionless_normal_residual_norm": mp.sqrt(residual),
            "signed_density_derivative_jump": -2/((mp.pi-2)*z2),
            "spatial_multiplier_variance": omitted,
            "single_power_spatial_control": other,
            "kinetic_gain": gain, "projected_kinetic_gain": gain/g[0]**2,
            "energy_t2": gain/2, "energy_t4": -form/24,
            "energy_abs_t5": acceleration(0)**2/120,
        }
        return {
            "scope": "conditional amplitude transport on the historical reflected wall",
            "transport": contract["composition"],
            "assumptions": ["identity material profile, equal reflected companion",
                            "unit total norm after multiplication by Lambda",
                            "frozen round gauge comparison, step F=1, combined Z0=1"],
            "coefficients": {k: mp.nstr(v, 30) for k, v in coeff.items()},
            "spatial_moments": [mp.nstr(v, 30) for v in g],
            "amplitude_transport": wall_measure.endpoint(8),
            "single_power_control": wall_measure.endpoint(5),
            "restriction_alone_produces_companion": False,
            "smooth_even_wall_density": False,
            "historical_normal_zero_mode_preserved": False,
            "acceleration_in_neumann_operator_domain": False,
            "physical_source_selected": False, "physical_prediction": False,
            "empirical_reference": None, "relative_error": None,
        }
