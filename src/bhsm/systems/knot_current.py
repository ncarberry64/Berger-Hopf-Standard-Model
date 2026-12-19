"""Charged upper spinor around a localized texture, projected Maxwell response.

This is a necessary azimuthal calculation for specified data. The upper
Dirac equation, scalar potential, polar current and state selection are open.
"""
from math import cos, isfinite, pi, sin

from scipy.integrate import quad, solve_ivp

from .gap_metric import fmt, require
from .knot_lift import moment

# 4 pi integral_0^1 p(x) x^2 dx = 1. Normalization of the upper trial only.
P0 = 3465/(512*pi)


def source_moments():
    """Integrate 1 and eta against the earlier two densities via radial moments."""
    actual = [moment(2, n)/4 for n in (0, 1)]
    linking = [moment(3, n)/2 for n in (0, 1)]
    require(actual[0] == linking[0] == 1 and linking[1] == 0 and 3*actual[1] == 1,
            "charge and helicity measure comparison")
    return {"test_functions": ["1", "eta"],
            "electric_density_over_charge": list(map(str, actual)),
            "unit_Hopf_measure": list(map(str, linking)),
            "helicity_density_equals_electric_density": False}


def envelope(x):
    """Return dimensionless upper density and radial derivative."""
    require(x >= 0 and isfinite(x), "nonnegative finite radius")
    y = max(0., 1-x*x)
    return P0*y**4, -8*P0*x*y**3


def angle(x, core):
    """A compact winding, constant on the outer collar. No dimensional fit."""
    require(0 < core < 1 and x >= 0, "positive core strictly inside unit envelope")
    t = x/core
    if t >= 1:
        return pi, 0.
    return pi*(15*t-10*t**3+3*t**5)/8, 15*pi*(1-t*t)**2/(8*core)


def driver(x, core):
    """p x times the azimuthal connection coefficient. Regular even where p=0."""
    p, dp = envelope(x)
    if x >= core:
        return -x*dp/2
    f, df = angle(x, core)
    return 2*p*sin(f)**2-x*(dp*cos(2*f)-2*p*df*sin(2*f))/2


def bare(core):
    """Dipole divided by q*s/D before Maxwell feedback."""
    def density(x):
        f, _ = angle(x, core)
        return 4*pi*x*x*envelope(x)[0]*sin(f)**2
    return 1-2*quad(density, 0, core, epsabs=1.e-13, epsrel=1.e-13)[0]/3


def dressed(core, gain):
    """Dipole ratio using the regular homogeneous solution of the adjoint ODE.

    gain = 2 q²/(Z D R). It is dimensionless, no material coefficient is read.
    """
    require(isfinite(gain) and 0 <= gain <= 10, "comparison gain outside test range")
    angle(0, core)
    if gain == 0:
        return bare(core)
    # The regular homogeneous solution is u=x²v, v''+4v'/x=gain*p*v.
    def system(x, y):
        v, dv, integral = y
        ddv = gain*envelope(x)[0]*v-4*dv/x if x else gain*P0/5
        return dv, ddv, x*x*v*driver(x, core)
    state = [1., 0., 0.]
    for start, end in ((0., core), (core, 1.)):
        result = solve_ivp(system, (start, end), state, method="DOP853",
                           rtol=2.e-12, atol=1.e-14, max_step=(end-start)/40)
        require(result.success, "azimuthal integration failed")
        state = result.y[:, -1]
    v, dv, integral = state
    require(3*v+dv > 0, "positive exterior matching denominator")
    return 8*pi*integral/(3*v+dv)


def audit():
    controls = []
    for core in (.25, .5, .75):
        for gain in (0., .01, .1, 1.):
            controls.append({"core_over_R": fmt(core), "gain": fmt(gain),
                             "dipole_over_qs_over_D": format(dressed(core, gain), ".9f")})
    return {
        "scope": "localized orientation of degree one, conditional azimuthal response",
        "assumptions": [
            "compact C2 spin lift with a constant collar outside its core",
            "radial upper density normalized separately, common positive constant Dirac denominator D",
            "no applied azimuthal current, flat slice, constant Maxwell stiffness Z",
            "trial data only, zero gain is the limit of the moment ratio",
        ],
        "charge_test": source_moments(),
        "zero_feedback_ratio_open_bounds": ["1/3", "1"],
        "controls": controls, "measured_dipole": None, "relative_error": None,
        "stationary_state_selected": False, "total_spinor_normalized_by_upper_alone": False,
        "chirality_determines_sign_of_moment": False,
    }
