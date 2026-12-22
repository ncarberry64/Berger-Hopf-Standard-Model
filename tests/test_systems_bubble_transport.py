"""Independent round spinor quadratures and projected dynamical checks."""
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from bhsm.systems import bubble_transport as bt, coupled


X = np.array([[0, 1], [1, 0]])
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1])
V = 2*np.pi**2


def grid(limit, orientation, surface=False, loop=False):
    # R=1. Integrate over chi, cos(theta), phi, dropping the appropriate
    # coordinates for the sphere and for its equatorial circle.
    t, w = np.polynomial.legendre.leggauss(20)
    chi, radial = limit*(t+1)/2, limit*w/2
    z, polar = np.polynomial.legendre.leggauss(4)
    if surface or loop:
        chi, radial = [limit], [1.]
    if loop:
        z, polar = [0.], [1.]
    angles = np.arange(6)*np.pi/3
    indices = np.indices((len(chi), len(z), len(angles))).reshape(3, -1)
    i, j, k = indices
    u, c = np.sin(chi)[i], np.cos(chi)[i]
    z, phi = np.asarray(z)[j], angles[k]
    s = np.sqrt(1-z*z)
    measure = np.asarray(radial)[i]*np.asarray(polar)[j]*(np.pi/3)*u**(1 if loop else 2)
    def times(a, mat):
        return a[:, None, None]*mat
    r = times(s*np.cos(phi), X)+times(s*np.sin(phi), Y)+times(z, Z)
    az = times(-np.sin(phi), X)+times(np.cos(phi), Y)
    xi = np.array([1, 0]) if orientation == 1 else np.array([0, 1])
    basis = np.zeros((len(i), 4, 2), dtype=complex)
    basis[:, :2, 0] = np.sqrt(1+c)[:, None]*xi
    basis[:, 2:, 1] = 1j*np.sqrt(1-c)[:, None]*(r@xi)
    return measure, basis/np.sqrt(V), np.kron(X, r), np.kron(X, az), u, c, s


def inner(w, bra, ket):
    return np.einsum("i,ijk,ijl->kl", w, bra.conj(), ket)


@pytest.mark.parametrize("orientation", [-1, 1])
@pytest.mark.parametrize("limit", [0.71, np.pi/2, 2.51, np.pi])
def test_signed_charge_outward_flux_and_equatorial_circulation(orientation, limit):
    v = mp.matrix([2, -3, 6])/7
    x, y, d = map(float, v)
    occupation = x*X+y*Y+d*Z
    expected = bt.angle_state(*v, limit, orientation)
    w, B, *_ = grid(limit, orientation)
    charge = inner(w, B, B)
    w, B, radial, *_ = grid(limit, orientation, surface=True)
    flux = inner(w, B, radial@B)
    w, B, _, az, *_ = grid(limit, orientation, loop=True)
    loop = inner(w, B, az@B)
    measured = [np.trace(occupation@observable) for observable in (charge, flux, loop)]
    np.testing.assert_allclose(measured, list(map(float, expected)), atol=2e-14, rtol=0)


@pytest.mark.parametrize("q,orientation", [(-1, 1), (-1, -1), (2, -1)])
def test_loaded_four_spinor_residual_and_maxwell_norms(q, orientation):
    z = 0.8
    params = bt.coefficients(0.61, z, q, orientation)
    state, _, leak = bt.stationary(params)
    x, _, d, a, _ = map(float, state)
    _, _, e, inertia, _ = map(float, params)
    w, B, _, az, u, c, s = grid(np.pi, orientation)
    np.testing.assert_allclose(inner(w, B, B), np.eye(2), atol=2e-14, rtol=0)
    # Gauss law for cos(chi), and direct norms of the axial one-form and its curl.
    assert 3*z*4*e*d == pytest.approx(2*q*q*d/V)
    assert z*(w@(u*s)**2) == pytest.approx(inertia)
    assert z*(w@(4*((c*s)**2+1-s*s))) == pytest.approx(4*inertia)
    loaded = (4*e*d*c)[:, None, None]*B-(q*a*u*s)[:, None, None]*(az@B)
    projected = inner(w, B, loaded)
    expected = e*d*Z-q*orientation*a*X/2
    np.testing.assert_allclose(projected, expected, atol=2e-15, rtol=0)
    residual = loaded-B@projected
    np.testing.assert_allclose(inner(w, residual, residual), float(leak)*np.eye(2), atol=2e-16)
    assert np.trace((x*X+d*Z)@projected).real == pytest.approx(2*e*d*d-q*orientation*a*x)
    # Coulomb energy enters once, with half the weight of the one-body potential.
    kinetic = np.trace((x*X+d*Z)@(1.5*X+0.61*Z+projected-e*d*Z/2)).real
    magnetic = z*a*a*(w@(4*((c*s)**2+1-s*s)))/2
    assert float(bt.energy(state, params)) == pytest.approx(kinetic+magnetic)


def test_free_evolution_against_unitary_conjugation_and_continuity():
    with mp.workdps(42):
        for mu in (mp.mpf(".0004"), mp.mpf(".9"), mp.mpf(3)):
            H = mp.matrix([[mu, 1.5], [1.5, -mu]])
            for t in (0, mp.mpf(".91"), mp.mpf("2.5")):
                U = mp.expm(-mp.j*t*H)
                x, y, d = bt.free(t, mu)
                assert mp.norm(U*mp.diag([1, -1])*U.H-mp.matrix(
                    [[d, x-mp.j*y], [x+mp.j*y, -d]])) < 200*mp.eps
                def cap(tau):
                    return bt.angle_state(*bt.free(tau, mu), mp.mpf(".85"))[0]
                flux = bt.angle_state(x, y, d, mp.mpf(".85"))[1]
                assert abs(mp.diff(cap, t)+flux) < 100*mp.eps
            assert mp.almosteq(mp.diff(lambda t: bt.free(t, mu)[2], 0, 2), -9)


def test_projected_invariants_leave_a_local_continuity_defect():
    with mp.workdps(42):
        params = bt.coefficients(mp.mpf(".65"), 1, q=-2, sign=-1)
        state = mp.matrix([2, -3, 6, 1, -2])/7
        velocity = mp.matrix(bt.dynamics(state, params))
        assert abs(mp.fdot(state[:3], velocity[:3])) < 50*mp.eps
        assert abs(mp.diff(lambda h: bt.energy(state+h*velocity, params), 0)) < 50*mp.eps
        # The finite projection preserves global integrals, yet d' differs from 3y.
        chi = mp.mpf("1.23")
        _, flux, _ = bt.angle_state(*state[:3], chi, -1)
        residual = velocity[2]*bt.angle_state(0, 0, 1, chi, -1)[0]+flux
        assert abs(residual) > mp.mpf(".01")
        assert mp.almosteq(residual, -4*params[-1]*state[3]*state[1]*mp.sin(chi)**3/(3*mp.pi))


def test_squared_frequencies_from_constrained_dynamical_jacobian():
    with mp.workdps(45):
        for mu in map(mp.mpf, [".0004", ".65", "2.3"]):
            params = bt.coefficients(mu, 1, -2)
            state, roots, _ = bt.stationary(params)
            base = mp.matrix(state)
            assert mp.norm(mp.matrix(bt.dynamics(base, params))) < 100*mp.eps
            x, _, d, _, _ = state
            # Remove the radial Bloch variation. Keep the field and its momentum.
            tangent = mp.matrix([[d, 0, -x, 0, 0], [0, 1, 0, 0, 0],
                                 [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]])
            J = mp.matrix(4)
            for j in range(4):
                def flow(h):
                    return tangent*mp.matrix(bt.dynamics(base+h*tangent[j, :].T, params))
                for i in range(4):
                    J[i, j] = mp.diff(lambda h: flow(h)[i], 0)
            assert 0 < roots[0] < roots[1]
            for t in map(mp.mpf, [-2, 0, 1, 3, 5]):
                assert mp.almosteq(mp.det(t*mp.eye(4)-J), mp.fprod(t*t+r for r in roots))


def test_saved_controls_and_scope():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())
    with mp.workdps(54):
        p = coupled.parameters(read("slice_path"), read("baseline")["results"]["family"]["kernel"])
        data = bt.audit(p, read("surface_flow"))
        result = data["maxwell_projection"]
        assert 0 < mp.mpf(result["d"]) < mp.mpf(result["d_upper_bound"])
        assert mp.mpf(result["mean_square_out_of_subspace_times_R_squared"]) > 0
        assert result["linearly_bounded_inside_projection"]
        assert not result["invariant_subspace_of_loaded_Dirac"]
        assert not data["localized_rest_electron_selected"] and not data["coupled_gravity_solved"]
