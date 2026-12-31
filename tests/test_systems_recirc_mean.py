"""Independent checks on partial reflection, shell averaging and the direct readout."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import boundary_drag, recirc_mean as mean
from bhsm.systems.boundary_faces import reflect
from bhsm.systems.transfer_rays import stationary


@pytest.fixture(scope="module")
def sky():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return stationary(json.loads(path.read_bytes()))


def test_rate_comparison_and_direct_signal(sky):
    record = mean.audit(*sky, boundary_drag.terminal(*sky))
    fresh, zero = record["fresh_rate"], record["zero_mean_impulse_rate"]
    assert record["initial"]["j_phi"] == -5
    assert record["initial"]["j_psi"] == 5
    assert fresh["mean_j_phi"] == pytest.approx(-5.02686443787)
    assert fresh["mean_delta_energy"] == pytest.approx(.000143590038, abs=1.e-10)
    assert zero["omega"] == pytest.approx(-.00531642205849)
    assert zero["mean_delta_j_phi"] == zero["mean_delta_energy"] == 0.
    assert zero["direct_differential"] == pytest.approx(-.000677180350825)
    assert not record["pointwise_convergence_proved"] and not record["physical_prediction"]


@pytest.mark.parametrize("omega", [np.sqrt(2)/5, -np.sqrt(3)/6])
def test_fixed_shell_measure_and_conserved_moments(sky, omega):
    flux, gamma = sky
    x, b, w, h, projected = mean.project(*sky, omega, 48)
    assert w.sum() == pytest.approx(1/(1-omega**2))
    np.testing.assert_allclose((w*x).sum(axis=1)/w.sum(axis=1),
                               omega*(1-abs(b[:, 0]))/(1-omega**2), atol=1.e-13)
    np.testing.assert_allclose((w*(h-projected)).sum(axis=1), 0., atol=1.e-12)
    # Original diamond via independent square coordinates p=u+v, m=u-v.
    t, weights = np.polynomial.legendre.leggauss(56)
    u, v = (t[:, None]+t)/2, (t[:, None]-t)/2
    k = 1-omega*u
    density = (1.5/gamma-flux.signed(u, v))*np.outer(weights, weights)/4
    for n in (0, 1, 2, 5):
        original = (density*k*(v/k)**n).sum()
        assert (w*projected*b**n).sum() == pytest.approx(original, abs=1.e-10)
    assert (w*h*x).sum() == pytest.approx((density*u).sum(), abs=1.e-10)
    # Orthogonal projection onto functions of b reduces the squared norm.
    assert (w*h*h).sum() == pytest.approx((w*(projected**2+(h-projected)**2)).sum())


def test_current_weights_against_closed_radial_integrals(sky):
    omega = -np.sqrt(2)/5
    x, b, w, h, projected = mean.project(*sky, omega, 48)
    u, v = x/(1+omega*x), b/(1+omega*x)
    # A full great circle has Z=mu+sigma*cos(2t). Use its first three moments.
    mu = u*u-v*v
    variance = (1-(u+v)**2)*(1-(u-v)**2)/2
    second = mu**2+variance
    third = mu**3+3*mu*variance

    def jacobi(sign):
        return np.array([(3*sign*mu-1)/2, (5*second-2*sign*mu-1)/2,
                         (35*sign*third-15*second-15*sign*mu+3)/8])

    change = w*(projected-h)
    expected = (change*(x*jacobi(1)+b*jacobi(-1))).sum(axis=(1, 2))*np.sqrt([2, 3, 4])
    np.testing.assert_allclose(mean.currents(x, b, omega, change), expected, atol=1.e-11)


def test_reflection_and_transmission_are_both_needed():
    omega = np.sqrt(2)/4
    x = -.25
    outputs = []
    for y in (.2, .7):
        energy, phi = reflect(y, 1+omega*x, x, omega)
        assert energy-omega*phi == pytest.approx(1.)
        assert phi == pytest.approx(-x+2*omega*y/(1-omega**2*y))
        outputs.append(phi)
    assert outputs[0] != outputs[1]
    pair = np.array([.7, 1.3])
    for fraction in (0., .2, .5, 1.):
        result = (1-fraction)*pair+fraction*pair[::-1]
        assert result.sum() == pytest.approx(pair.sum())
        loss = pair@pair-result@result
        assert loss == pytest.approx(2*fraction*(1-fraction)*(pair[1]-pair[0])**2)


def test_fixed_distribution_and_domain(sky):
    omega = -np.sqrt(2)/7

    class Invariant:
        def signed(self, u, v):
            k = 1-omega*u
            return 1.5-(1+(v/k)**2)/k**4

    x, b, w, h, projected = mean.project(Invariant(), 1., omega, 24)
    np.testing.assert_allclose(projected, 1+b*b, atol=1.e-13)
    np.testing.assert_allclose(mean.currents(x, b, omega, w*(projected-h)), 0., atol=1.e-13)
    for bad in (0., 1., -1., float("nan")):
        with pytest.raises(ValueError):
            mean.project(*sky, bad, 24)
