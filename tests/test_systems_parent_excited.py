"""Check the first two negative spatial levels and their free charged currents."""
from math import pi

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems.parent_excited import K, J, SPIN, rest, texture, columns
from bhsm.systems.parent_location import relative

MU = .00044593659684763
I = np.eye(2)


def test_higher_eigenvalue_from_three_group_derivatives():
    rng = np.random.default_rng(2026)
    for _ in range(12):
        p = rng.normal(size=4)
        p /= np.linalg.norm(p)
        T = texture(p)
        W = -1j*SPIN[2]@T
        h = 1.e-5
        D = -1.5*T
        for s in SPIN:
            def along(t):
                return 1j*SPIN[2]@(np.cos(t)*I+1j*np.sin(t)*s)@W
            D -= 1j*s@((along(h)-along(-h))/(2*h))
        np.testing.assert_allclose(D, -2.5*T, atol=1.e-9)
        np.testing.assert_allclose(T@J, J@T.conjugate(), atol=1.e-13)


def sources(modes, point, delta):
    a, b = columns(modes, texture(point), delta)
    def leg(v):
        return np.array([np.linalg.norm(v)**2]+[
            np.vdot(v, SPIN[0]@v@s.T).real for s in SPIN])
    return sum(leg(a[:, :, j])-leg(b[:, :, j]) for j in range(2))


def test_pauli_signs_charge_and_transverse_current():
    modes = [rest(k, MU) for k in K]
    for k, vec in zip(K, modes):
        H = -k*SPIN[0]+MU*SPIN[2]
        e = np.hypot(k, MU)
        np.testing.assert_allclose(H@vec, e*vec)
        np.testing.assert_allclose(H@(J@vec), -e*(J@vec))
    delta = .0001
    for t in (0, .44, 1.6, 3.6):
        state = [v*np.exp(-1j*t*np.hypot(k, MU)) for k, v in zip(K, modes)]
        basis = np.eye(4)
        fields = np.array([sources(state, u, delta) for u in basis])
        assert .99*delta < np.linalg.norm(fields[:, 0]) <= delta
        assert .5*delta < np.linalg.norm(fields[:, 1:], ord=2) <= delta
        gram = 0
        for p in np.vstack([basis, -basis]):
            a, b = columns(state, texture(p), delta)
            legs = np.concatenate([a.reshape(4, 2), b.reshape(4, 2)], axis=1)
            gram += legs.conj().T@legs/8
            np.testing.assert_allclose(sources(state, p, 0), 0, atol=1.e-13)
        np.testing.assert_allclose(gram, np.eye(4), atol=1.e-13)
        p = np.array([.5, -.5, .5, .5])
        np.testing.assert_allclose(sources(state, p, delta), p@fields, atol=1.e-13)


def test_positive_launch_not_reselected_at_period_boundaries():
    times = np.linspace(0., 9., 721)
    z = []
    for k in K:
        def rhs(t, a):
            m = MU*(1+np.sin(pi*t)**2/128)
            return -1j*(-k*SPIN[0]+m*SPIN[2])@a
        sol = solve_ivp(rhs, (0, 9), rest(k, MU).astype(complex), t_eval=times,
                        method="DOP853", atol=1.e-13, rtol=1.e-12)
        assert sol.success
        a, b = sol.y
        z.append(abs(a)**2-abs(b)**2)
        assert max(abs(a+b)) < .55*MU
    assert min(z[0]-z[1]) > .207*MU


def test_rank_map_in_excited_frame():
    modes = [rest(k, MU) for k in K]
    def matrix(chi, mass=MU):
        # T=diag(exp(i chi),exp(-i chi)), spatial degree +1.
        T = np.diag([np.exp(1j*chi), np.exp(-1j*chi)])
        v = modes if mass else [np.array([1., -1.])/np.sqrt(2)]*2
        return columns(v, T)[0]
    x = np.unique(np.r_[np.linspace(0, pi-.005, 30), pi-np.geomspace(1.e-8, .005, 150), pi])
    m = np.array([relative(*matrix(t))[0] for t in x])
    phases = np.unwrap(np.angle(m[:, 0, 0]/m[:, 1, 1]))/2
    assert phases[-1]-phases[0] == pytest.approx(-pi)
    assert np.linalg.norm(matrix(pi, 0)) < 1.e-14
    assert min(np.linalg.svd(q, compute_uv=False)[-1] for q in matrix(pi)) > .051*MU
