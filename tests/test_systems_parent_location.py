"""Check the observable on arbitrary occupied bases and against exact spatial modes."""
from fractions import Fraction as Q
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems.parent_location import charge_floor, polar, relative, shell_center

M = .00044593659684763
D = -M/(2*np.hypot(1.5, M))
Z = -.65*M


def blocks(chi, lam, axis):
    a, b = np.sqrt((1+Z)/2), np.sqrt((1-Z)/2)*np.exp(1j*lam)
    I = np.eye(2)
    W = np.cos(chi)*I-1j*np.sin(chi)*axis
    r, s = np.sqrt((1+D)/2), np.sqrt((1-D)/2)
    return r*a*I+s*b.conjugate()*W, r*b*I+s*a*W


def test_full_rank_basis_and_phase():
    rng = np.random.default_rng(48)
    for _ in range(35):
        def unitary():
            return np.linalg.qr(rng.normal(size=(2, 2))+1j*rng.normal(size=(2, 2)))[0]
        u, v = unitary(), unitary()
        a, b = blocks(rng.uniform(0, pi), rng.uniform(-pi, pi), np.diag([1, -1]))
        before, inside = relative(a, b)
        after, rotated = relative(u@a@v, u@b@v)
        np.testing.assert_allclose(after, v.conj().T@before@v, atol=1.e-12)
        assert inside == rotated
    with pytest.raises(ValueError, match="rank loss"):
        polar(np.diag([1, 0]))


@pytest.mark.parametrize("phase", [0., .007, 1.2, 2.1, pi-.0004, pi])
def test_degree_and_shell_from_eigenphases(phase):
    center = shell_center(1., np.exp(1j*phase))
    x = np.unique(np.r_[np.linspace(0, pi, 61),
                        np.clip(center+np.linspace(-6*M, 6*M, 501), 0, pi)])
    values = [relative(*blocks(y, phase, np.diag([1, -1]))) for y in x]
    T = np.array([q[0] for q in values])
    angle = np.unwrap(np.angle(T[:, 1, 1]/T[:, 0, 0]))/2
    assert np.min(np.diff(angle)) > -1.e-10 and angle[-1] == pytest.approx(pi)
    assert np.any([r[1] for r in values])
    assert max(abs(y-center) for y, r in zip(x, values) if r[1]) < 4*M
    assert quad(lambda t: 2*np.sin(t)**2/pi, pi/4, 3*pi/4)[0] == pytest.approx(.5+1/pi)


def test_nonscreened_dipole_mass_normalization():
    avg = quad(lambda t: abs(np.cos(t))*2*np.sin(t)**2/pi, 0, pi)[0]
    floor = charge_floor(8)
    assert Q(3, 10) < floor < .99*avg
    assert 1.72*16*M/(pi*float(floor)) < .014
