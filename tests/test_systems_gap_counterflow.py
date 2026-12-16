"""Recover mean currents and forces directly, including sheet jump terms."""
from math import pi

import numpy as np
import pytest
import sympy as sp

from bhsm.systems.gap_counterflow import stripe


@pytest.mark.parametrize("phase", [-.75, 0., pi/2, 2.25])
def test_two_planes(phase):
    k, H, a, b, Z, kappa, q, s = 1.25, .92, .4, -.8, 1.7, .06, -1., -1
    params = dict(Z=Z, kappa=kappa, q=q, spin=s)
    row = stripe(k, H, phase, a, b, **params)
    lam = kappa*s/(2*q)
    phase_x = 2*pi*np.arange(127)/127
    c, d = phase_x, phase_x-phase
    lo, hi = a*np.cos(c), b*np.cos(d)
    L, R = a*np.sin(c), b*np.sin(d)
    damp = np.exp(-k*H)
    top = np.mean(hi*lam*(R+damp*L)/2)
    bottom = np.mean(lo*lam*(L+damp*R)/2)
    assert top == pytest.approx(row["advected_top_y"], abs=1e-15)
    assert bottom == pytest.approx(row["advected_bottom_y"], abs=1e-15)
    # Exclude self-fields in the mechanical traction, or average the two sides.
    assert np.mean(hi*lo*damp/(2*Z)) == pytest.approx(row["electric_opening_pressure"])
    assert np.mean(hi*L*damp/(2*Z)) == pytest.approx(row["electric_pattern_shear"])
    for z in (-.1, .4*H, .8*H, 1.1*H):
        dl, du = np.exp(-k*abs(z)), np.exp(-k*abs(z-H))
        dx = (L*dl+R*du)/2
        dz = (lo*dl*np.sign(z)+hi*du*np.sign(z-H))/2
        current = (bottom if z > 0 else 0)+(top if z > H else 0)
        assert -lam*np.mean(dx*dz)+current == pytest.approx(0, abs=1e-16)
    # Compute the symmetric cross term of one momentum wave in the other shift.
    Pc_hi = s*k*R/(4*q)
    Pc_lo = s*k*L/(4*q)
    cross = np.mean(Pc_hi*lam*L*damp/2+Pc_lo*lam*R*damp/2)/2
    assert k*cross == pytest.approx(row["vector_opening_pressure"], abs=1e-15)
    for key in ("electric", "vector"):
        def energy(h, shift):
            r = stripe(k, h, phase+k*shift, a, b, **params)
            scale = r["vector_energy_fraction"] if key == "vector" else 1.
            return scale*r["electric_cross_energy"]
        eps = 1.e-5
        assert (energy(H-eps, 0)-energy(H+eps, 0))/(2*eps) == pytest.approx(
            row[key+"_opening_pressure"], abs=1.e-11)
        assert (energy(H, -eps)-energy(H, eps))/(2*eps) == pytest.approx(
            row[key+"_pattern_shear"], abs=1.e-11)


def test_local_field_survives_zero_mean():
    x, z = sp.symbols("x z")
    phi = sp.Function("phi")(x, z)
    dx, dz = -phi.diff(x), -phi.diff(z)
    rho = dx.diff(x)+dz.diff(z)
    advective = rho*dx
    geometry = (-dx*dz).diff(z)-(dx*dx).diff(x)
    expected = -((dx**2+dz**2)/2).diff(x)
    assert sp.expand(advective+geometry-expected) == 0
    actual = expected.subs(phi, sp.cosh(z)*sp.cos(x)).doit()
    assert sp.simplify(actual+sp.sin(2*x)/2) == 0


def test_parities():
    def at(phase, s):
        return stripe(1., .7, phase, 1., .6, Z=1., kappa=.02, q=-1., spin=s)
    for row in (at(-.3, 1), at(.3, -1)):
        assert row["advected_top_y"] == -at(.3, 1)["advected_top_y"]
        assert row["vector_opening_pressure"] == at(.3, 1)["vector_opening_pressure"]
    with pytest.raises(ValueError):
        at(0, 0)
