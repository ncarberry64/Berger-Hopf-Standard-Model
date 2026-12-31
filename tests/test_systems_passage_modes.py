"""Independent checks of charged radial modes, connection and pole subtraction."""
import json
from math import pi, sqrt
from pathlib import Path as FilePath

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import eigh

from bhsm.systems import passage_modes as pm
from bhsm.systems import transition_kernel


@pytest.fixture(scope="module")
def weak():
    return json.loads((FilePath(__file__).resolve().parents[1]/"artifacts/systems/weak.json").read_bytes())


def _phase_columns(log_radius, beta, order=12, keep=4):
    """Full canonical displacement and momentum, without the rank-one square root."""
    d, v = pm.radial(order)
    radius = np.exp(log_radius)
    trace = beta*radius**4*np.outer(v, v)
    mass = (np.eye(order)+trace)/(3*radius**6)
    stiff = (np.diag(d)+3*trace)/(3*radius**6)
    y, e = eigh(stiff, mass, driver="gv")
    q = np.sqrt(y[:keep])
    e = e[:, :keep]*np.sign(v@e[:, :keep])
    return q, np.vstack((e/np.sqrt(2*q), -1j*(mass@e)*np.sqrt(q/2)))


@pytest.mark.parametrize("beta", [.05, .4, 2., 7.])
def test_connection_from_moving_canonical_columns(beta):
    q, w, frame = pm.modes(beta, 12, 4)
    metric = 1j*np.kron([[0, 1], [-1, 0]], np.eye(12))
    direct, z = _phase_columns(0., beta)
    np.testing.assert_allclose(q, direct, atol=1e-10, rtol=0)
    np.testing.assert_allclose(z.conj().T@metric@z, np.eye(4), atol=1e-12)
    # Differentiate the displacement AND momentum of each mode. A derivative
    # of the coordinate eigenvector alone misses the time-dependent mass.
    h = 2.e-5
    q1, z1 = _phase_columns(h, beta)
    q0, z0 = _phase_columns(-h, beta)
    np.testing.assert_allclose(z.conj().T@metric@((z1-z0)/(2*h)), frame, atol=3e-8, rtol=0)
    np.testing.assert_allclose((q1*q1-q0*q0)/(2*h), -4*w*(q*q-3), atol=3e-7, rtol=0)
    np.testing.assert_allclose(frame+frame.T, 0., atol=1e-13)


def _shoot_and_normalize(q):
    """Integrate regular cap amplitudes with an independent bulk norm integral."""
    def rhs(x, state):
        u, b, integral = state
        s = np.sin(x)
        t = x-s*np.cos(x)
        weight = 4*t*(pi-t)/pi**2
        slope = 2*s**3*(pi-2*t)/(t*(pi-t))
        return ((1-q*q*s*s/3)*b/s, (3*u-(slope+2*np.cos(x))*b)/s,
                weight*s**3*b*b)

    sol = solve_ivp(rhs, (1.e-4, pi/2), (1., (sqrt(37)-5)/2, 0.), method="DOP853",
                    rtol=1e-10, atol=1e-13, max_step=.008)
    assert sol.success
    u, b, integral = sol.y[:, -1]
    return 3*u/b, integral/b**2


@pytest.mark.parametrize("beta", [.04, .5, 6.2])
def test_first_three_frequencies_and_residues_by_bulk_norm(beta):
    q, w, _ = pm.modes(beta, 16, 3)
    for freq, fraction in zip(q, w):
        ratio, bulk = _shoot_and_normalize(freq)
        assert ratio == pytest.approx(beta*(freq**2-3), rel=2e-8)
        assert fraction == pytest.approx(beta/(beta+bulk), rel=2e-8)


def test_static_to_transfer_cap_across_dirichlet_zero():
    values = [0., sqrt(3.), 2.5, sqrt(8.63), 3., sqrt(9.14)]
    for omega in values:
        response, _ = transition_kernel.shooting(omega**2, 1.e-4, .01)
        assert pm.cap_ratio(omega, 16) == pytest.approx(1/response, abs=1e-9, rel=0)
    d, _ = pm.radial(16)
    assert abs(pm.cap_ratio(np.sqrt(d[0]), 16)) < 1.e-12


@pytest.mark.parametrize("family,radius_unit", [("tau", 1.), ("mu", .1), ("mu", 1.)])
def test_projected_spin_weights_and_schur_reconstruction(weak, family, radius_unit):
    # A common anchor permits one matrix Schur complement. It tests the
    # normalized h-h, h-l and l-l entries including the second tau exit.
    omega = 3.01
    path = pm.Path.saved(weak, family, radius_unit, anchor=omega)
    a = float(weak["results"]["levels"]["channels"][family+"_e"]["first_vR"])
    electric, _ = transition_kernel.shooting(omega**2, 1.e-4, .01)
    signed = transition_kernel.projected(omega, path.beta(a)*electric, 1)
    n = len(path.y)
    mass = np.array(path.y)*a/sqrt(2)
    e = np.hypot(mass, 1.5)
    chiral = (1+1.5/e)/2
    chiral[0] = (1-1.5/e[0])/2
    expected = np.full((n, n), float(signed["ll"])/2)
    expected[0, 1:] = expected[1:, 0] = float(signed["hl"])/sqrt(2)
    expected[0, 0] = float(signed["hh"])+2
    expected *= np.sqrt(np.outer(chiral, chiral))/(pi*a)**2
    for keep in [1, 3, 5]:
        block = pm.Path.saved(weak, family, radius_unit, anchor=omega, keep=keep).state(a)
        np.testing.assert_allclose(block.target, expected, rtol=1.e-7, atol=1.e-22)
        assert np.all(block.h[0, n:] > 0) and np.all(block.h[1:n, n:] < 0)
        schur = block.h[:n, n:]@np.linalg.solve(
            (1.5+omega)*np.eye(keep)-block.h[n:, n:], block.h[n:, :n])
        np.testing.assert_allclose(schur, block.poles, rtol=1.e-12, atol=1.e-23)
        # Compare without subtracting a large kinetic term from a small shift.
        np.testing.assert_allclose(block.h[:n, :n]+schur, np.diag(block.diag[:n])+expected,
                                   rtol=2.e-14, atol=1.e-19)
        generator = block.generator(.03)
        np.testing.assert_allclose(generator, generator.conj().T, atol=1.e-14)
        np.testing.assert_allclose(block.parts().sum(axis=0), block.h/block.radius, atol=1.e-15)


@pytest.mark.parametrize("beta", [.02, 2., 7., 5.6e5])
def test_order_refinement(beta):
    q, w, f = pm.modes(beta, 16, 3)
    q2, w2, f2 = pm.modes(beta, 20, 3)
    np.testing.assert_allclose(q, q2, atol=3e-10, rtol=0)
    np.testing.assert_allclose(w, w2, atol=2e-11, rtol=1e-8)
    np.testing.assert_allclose(f, f2, atol=3e-10, rtol=1e-8)


def test_resolution_and_matching_domain(weak):
    with pytest.raises(ValueError):
        pm.modes(0., 12, 2)
    with pytest.raises(ValueError):
        pm.modes(1., 12, 13)
    path = pm.Path.saved(weak, "tau", 1.)
    q = path.state(path.initial).q[0]
    with pytest.raises(ValueError, match="pole"):
        pm.Path.saved(weak, "tau", 1., anchor=q).state(path.initial)
