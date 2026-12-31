"""Direct contact, impulse and lifetime checks in the torus-invariant optical chart."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import circulation_moving as cm, circulation_streams as cs
from bhsm.systems import selection_twist as st


def saved(key):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems"/(key+".json")).read_bytes())


@pytest.fixture(scope="module")
def pair():
    a = cm.Linked(saved("electron"), 5)
    return a, cs.response(a, a.lam/3)


def test_finite_density_and_current_match_direct_sources(pair):
    a, result = pair
    c = result[-1]
    rho, j = st.finite_profile(a, c)
    *_, r0, j0 = a.sources(c)
    for k in range(0, len(a.y), 11):
        y = Q(float(a.y[k]))
        assert abs(float(rho(y))-r0[k]) < 2.e-11
        assert abs(float(j(y))-j0[k]) < 2.e-11
    assert st.integral(rho) == 0
    assert st.bernstein_floor(st.half_pairing(j, st.mirror(j))) > Q(1, 10)


def test_impulse_rotates_the_current_without_moving_the_charge(pair):
    a, result = pair
    c = result[-1]
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    spinor = np.stack((u, 1j*d), axis=-1).reshape(len(u), 4)
    x, y, z = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
    vacancy = spinor[::-1]@np.kron(y, z).T
    def mean(s, op):
        return np.einsum("ij,jk,ik->i", s.conj(), op, s).real
    for theta in (.17, .84, -1.23):
        turn = np.cos(theta/2)*np.eye(4)-1j*np.sin(theta/2)*np.kron(x, np.eye(2))
        for state in (spinor, vacancy):
            rotated = state@turn.T
            np.testing.assert_allclose(mean(state, np.eye(4)), mean(rotated, np.eye(4)), atol=1.e-12)
            for axis in (y, z):
                op = np.kron(z, axis)
                np.testing.assert_allclose(mean(rotated, op), np.cos(theta)*mean(state, op), atol=1.e-12)


def test_contact_pairing_from_exterior_derivative():
    y = np.linspace(.01, .99, 65)
    a, b = 2-y*y, 1+y
    f, g = y*a, (1-y)*b
    df, dg = 2-3*y*y, -2*y
    expected = 2*(g*df-f*dg)
    np.testing.assert_allclose(st.pairing(y, a, b, -2*y, 1.), expected)
    np.testing.assert_allclose(st.pairing(y, a, -b, -2*y, -1.), -expected)
    np.testing.assert_allclose(st.pairing(y, b, b, 1., 1.), 2*b*b)


def test_weighted_loss_and_radial_energy(pair):
    a, result = pair
    y, w = a.y, a.w
    j, q = 1+.6*y, 2-.4*y
    r = result[0]["electric"]
    u = .5*(j-q)/(j+q)
    loss = st.pairing(y, j, q, .6, -.4)/2-(y*j*j+(1-y)*q*q+r*r)
    assert abs(w@(loss/(j+q)**2+2*u*u+(r/(j+q))**2)) < 1.e-13
    assert w@(loss/(j+q)**2) < 0.
    integrated_flux = -w@(2*np.sqrt(y*(1-y))*r/a.lam)
    assert abs(integrated_flux-w@((y-.5)*result[0]["charge"])) < 1.e-10


def test_monotone_projection_control_is_sharp_at_oscillator_level(pair):
    a, _ = pair
    bounds = st.limits(.70, a.lam)
    minimum = bounds["hopf_electric_lower"]
    force = 2*a.lam
    # Centered odd potential, linear at first and then at maximal force.
    switch = force/(4*minimum)-.5
    assert switch > 0.
    s = np.linspace(0., np.pi/4, 91)
    velocity = minimum*np.cos(2*s)+(force/2-2*minimum*switch)*np.sin(2*s)
    assert np.min(velocity) >= minimum-1.e-15
    assert abs(velocity[-1]-minimum) < 1.e-14
    assert abs(bounds["duration_upper"]-2*(switch+np.pi/4)) < 1.e-8


def test_dipole_and_orientation_requirements(pair):
    a, _ = pair
    row = st.audit(saved("electron"), saved("circulation"), pair)
    assert row["initial_dipole"] > .70
    assert row["half_hand"]["duration_upper"] < 2*np.pi
    assert row["normalized_mean_pairing_coefficient"] > 13.
    assert not row["intrinsic_twist_derived"]
    with pytest.raises(ValueError):
        st.limits(.7, a.lam, hand=1.)
