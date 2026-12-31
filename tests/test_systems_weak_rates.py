"""Independent spin traces and contact readouts on the three retained pairs."""
from fractions import Fraction as Q
from math import pi, sqrt

import mpmath as mp
import numpy as np
import pytest

from bhsm.systems import weak_rates as rates


def _trace(nu, heavy, light, anti, m):
    """Trace both currents with positive four-momenta, before or after crossing."""
    eye = np.eye(2)
    zero = 0*eye
    gamma = [np.diag([1, 1, -1, -1])]
    for s in (np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])):
        gamma.append(np.block([[zero, s], [-s, zero]]))
    signs = [1, -1, -1, -1]
    left = (np.eye(4)-1j*gamma[0]@gamma[1]@gamma[2]@gamma[3])/2
    def spin(p, mass=0):
        assert p[0] > 0 and abs(np.dot(p, np.array(p)*signs)-mass**2) < 1e-12
        return sum(t*g*c for t, g, c in zip(signs, gamma, p))+np.eye(4)*mass

    n, h, l, a = spin(nu), spin(heavy, 1), spin(light, m), spin(anti)
    return sum(signs[i]*signs[j]*np.trace(n@u@left@h@v@left)
               * np.trace(l@u@left@a@v@left)
               for i, u in enumerate(gamma) for j, v in enumerate(gamma))/2


@pytest.mark.parametrize("m,x", [(0., 0.45), (.32, .11), (.6, .82)])
def test_unpolarized_decay_trace(m, x):
    e, k = (1+x)/2, (1-x)/2
    z = m*m/x
    light = [e*(1+z)/2, sqrt(x)*(1-z)/2, 0, k*(1+z)/2]
    nu = np.array([e, 0, 0, k])-light
    value = _trace(nu, [1, 0, 0, 0], light, [k, 0, 0, -k], m)
    assert value == pytest.approx(rates.spin_average(x, 1, m*m, 1), abs=1e-13)


@pytest.mark.parametrize("c", [-1., -.43, .21, 1.])
def test_crossed_spin_trace(c):
    m, s = .25, 2.3
    root = sqrt(s)
    p, q = (s-m*m)/(2*root), (s-1)/(2*root)
    out = [q, q*sqrt(1-c*c), 0, q*c]
    value = _trace([p, 0, 0, p], np.array([root, 0, 0, 0])-out,
                   [root-p, 0, 0, -p], out, m)
    assert value == pytest.approx(rates.spin_average(s, 1, m*m, 1), abs=1e-13)


@pytest.mark.parametrize("r", [Q(0), Q(1, 50000), Q(1, 4), Q(81, 100), Q(999999, 1000000)])
def test_phase_by_integration(r):
    with mp.workdps(74):
        a = mp.mpf(r.numerator)/r.denominator
        exact = mp.quad(lambda x: 12*(1-x)**2*(x-a)**2/x, [a, 1])
        assert mp.almosteq(mp.mpf(str(rates.phase(r))), exact, rel_eps=mp.mpf("1e-42"))


def test_threshold_and_invalid_masses():
    assert rates.phase(Q(1)) == 0
    with pytest.raises(ValueError):
        rates.phase(Q(2))
    with pytest.raises(ValueError):
        rates.readout(Q(1), Q(1), Q(2))


def test_crossing_with_same_y_and_changed_exchange():
    for u in (Q(5, 4), Q(3)):
        first, second = [rates.readout(Q(1, 80), Q(1, 800), p, u) for p in (2, 3)]
        assert first["crossing_ratio"] == second["crossing_ratio"]
        ratio = 192*pi**2*float((u-1)**2/u)/float(first["phase"])
        assert float(first["crossing_ratio"]) == pytest.approx(ratio, rel=2e-11)
        assert float(second["partial_width_over_M"]) == pytest.approx(
            2.25*float(first["partial_width_over_M"]), rel=1e-10, abs=0)
