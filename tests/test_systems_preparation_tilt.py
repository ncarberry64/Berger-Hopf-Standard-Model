"""Verify the momentum transfer available from a tilted material contact."""
import numpy as np
import pytest

from bhsm.systems.preparation_tilt import hit, spectrum


def test_exact_tilted_reflection():
    rng = np.random.default_rng(501)
    y, slope, tilt, omega, c = .4, .23, -.6, .11, .3
    v = rng.normal(size=(40, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    inv = np.array([-1., 4*y*(1-y), 1/y, 1/(1-y)])
    p = np.c_[-np.ones(len(v)), v/np.sqrt(inv[1:])]
    after = hit(y, p, omega-c*tilt, slope, tilt)
    assert max(abs(((after*inv)*after).sum(axis=1))) < 1.e-12
    assert max(after[:, 0]) < 0
    assert np.max(abs(hit(y, after, omega-c*tilt, slope, tilt)-p)) < 1.e-12
    assert np.max(abs((after-p)@np.array([1., 0., omega, c]))) < 1.e-12
    assert max(abs(after[:, 3]-p[:, 3])) > .1
    assert np.array_equal(hit(y, p, omega, slope, 0.)[:, 3], p[:, 3])


def test_pattern_with_nonsymmetric_tilt():
    y, p = .5, np.array([-1., 0., .5, .5])
    a = hit(y, p, .1, 0., -.5)
    assert abs(a[3]-p[3]+(-.5)*(a[2]-p[2])) < 1.e-12
    assert abs(a[3]) != pytest.approx(abs(p[3]))
    with pytest.raises(ValueError):
        hit(y, p, 2., 0., 0.)


@pytest.mark.parametrize("m", [0, 1, 2, 3, 4])
def test_ripple_frequencies(m):
    assert spectrum(m, 6) == [(2*j+m)*(2*j+m+3) for j in range(7)]
