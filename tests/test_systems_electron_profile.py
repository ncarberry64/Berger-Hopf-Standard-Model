"""Checks of the charge-independent profile on the existing smooth optical solution."""
from fractions import Fraction

import numpy as np
import pytest
from numpy.polynomial import Chebyshev

from bhsm.systems import electron_profile as ep
from bhsm.systems.encapsulation_contact import build
from scripts.bhsm_deformation import inputs


@pytest.fixture(scope="module")
def frozen():
    previous = inputs()
    a, state = build(previous["electron"], previous["circulation"])
    return a, state, ep.audit(previous, (a, state))


def test_homogeneous_partner_and_proper_contrasts(frozen):
    a, state, report = frozen
    s, gamma, ell = (report[k] for k in ("ambient_scale", "gamma", "ell"))
    rho = report["ambient_density"]
    np.testing.assert_allclose([4*ell*s**3, gamma*rho, rho*s**4],
                               [6*s, ell, report["ambient_optical_density"]], atol=1.e-12, rtol=1.e-15)
    assert max(report["checks"].values()) < 1.e-10
    d, q, _, energy, pressure, _ = ep._profiles(a, state)
    z = (2*a.y-1)**2
    u, du, lap, _ = state[1]
    scale = 1+gamma*u
    # Direct unsubtracted Einstein rows at each archived radial node.
    grad = 4*a.y*(1-a.y)*(gamma*du)**2
    e = (3*scale**2-2*scale*gamma*lap+grad)/scale**4
    p = (-scale**2+4*scale*(1-2*a.y)*gamma*du+3*grad)/scale**4
    np.testing.assert_allclose(e/gamma-2*rho, energy["total"](z)/scale**4, atol=3.e-12, rtol=0.)
    np.testing.assert_allclose(p/gamma+2*rho/3, pressure["total"](z)/scale**4, atol=2.e-12, rtol=0.)
    assert max(energy["flow"](z)) < 0 < min(energy["total"](z))
    assert max(pressure["total"](z)) < 0
    assert abs(q(.5)) < 1.e-12
    assert np.max(abs(d(z)-gamma*u)) < 1.e-24
    samples = report["samples"]
    assert samples["midpoint"]["fractional_volume_change"] < samples["axis"]["fractional_volume_change"] < 0
    assert not report["physical_prediction"] and not report["compression_identified"]


def _moments(flux, bath, y):
    """Independent angular integration in the local unit sphere of momenta."""
    t, w = np.polynomial.legendre.leggauss(32)
    b = np.arange(64)*(2*np.pi/64)
    h = np.sqrt(1-t[:, None]**2)
    v = np.stack((t[:, None]+0*b, h*np.cos(b), h*np.sin(b)), axis=-1)
    f = bath-flux.signed(np.sqrt(y)*v[..., 1], np.sqrt(1-y)*v[..., 2])
    weights = w[:, None]*f/128
    return np.sum(weights), np.einsum("ij,ija,ijb->ab", weights, v, v)


def test_optical_flow_from_unprojected_paths(frozen):
    _, state, report = frozen
    flow = report["markers"]["flow"]
    y, bath = flow["y"], report["bath"]
    flux = state[3]
    rho, stress = _moments(flux, bath, y)
    np.testing.assert_allclose(rho, flow["optical_density"], rtol=0., atol=2.e-9)
    np.testing.assert_allclose(stress, flow["optical_pressure"], rtol=0., atol=2.e-9)
    h = 1.e-5
    deriv = (_moments(flux, bath, y+h)[0]-_moments(flux, bath, y-h)[0])/(2*h)
    np.testing.assert_allclose(deriv, flow["optical_density_y"], rtol=1.e-8)
    assert 0.90005 < y < 0.90006 and 0.48 < flow["charge_share"] < 0.49
    assert flow["signed_charge"] > 3 and flow["signed_charge_y"] > 19


def test_proper_maxima_and_signs(frozen):
    a, state, report = frozen
    d, q, base, energy, _, _ = ep._profiles(a, state)
    for name, marker in report["markers"].items():
        bound = report["interpolant_bounds"][name]["density"]
        assert bound["signed_gradient_lower"] > 0 and bound["concavity_lower"] > 0
        y = marker["y"]
        grid = (2*(y+np.array([-.001, 0., .001]))-1)**2
        s = 1+d(grid)
        if name == "inverse_volume":
            slope = -3*report["ambient_scale"]**3*d.deriv()(grid)/s**4
        else:
            n = energy[name]
            slope = (n.deriv()(grid)-4*n(grid)*d.deriv()(grid)/s)/s**4
        radial = -4*np.sqrt(grid*(1-grid))*slope/s
        np.testing.assert_allclose(radial[1], marker["gradient"], rtol=1.e-12)
        assert max(abs(radial[0]), abs(radial[2])) < abs(radial[1])
        assert 0 < marker["charge"] < report["half_charge"]
        assert (marker["curvature"] < 0) == (name in ("flow", "inverse_volume"))
    assert report["markers"]["inverse_volume"]["y"] < report["markers"]["flow"]["y"]
    assert report["markers"]["total"]["curvature"] < 3.e-10


def test_exact_coefficient_margins_and_failure():
    # Check the derivative scale and product convention in 2z-1.
    a, b = [Fraction(i) for i in range(5)], [Fraction(i) for i in (1, -2, 3)]
    p, q = [Chebyshev(list(map(float, c)), domain=ep.DOMAIN) for c in (a, b)]
    np.testing.assert_allclose(np.array(ep._derivative(a), float), p.deriv().coef)
    np.testing.assert_allclose(np.array(ep._product(a, b), float), (p*q).coef)
    zero = Chebyshev([0.], domain=ep.DOMAIN)
    with pytest.raises(ValueError, match="strictly monotone"):
        ep._bounds(zero, (ep.Z-.25)**2, True)
