"""Chart conversion and phase dependence of the fifth-order charged projection."""
import numpy as np

from scripts import bhsm_fifth_return as ret
from bhsm.systems import triad as tr


def evaluate(keys, columns, a):
    def prod(key):
        return np.prod([a[i-1] if i > 0 else a[-i-1].conj() for i in key])
    return np.array([prod(key) for key in keys])@columns


def test_quintic_chart_chain():
    rng = np.random.default_rng(9865)

    def draw(n):
        return rng.normal(size=(n, 3))+1j*rng.normal(size=(n, 3))

    zs, a = draw(2)
    a = .25*a
    p3, p5 = draw(18), draw(60)
    v3 = ret.rates(zs, tr.TRIPLES, p3)
    direct = ret.rates(zs, ret.f.FIFTH, p5)
    v5 = direct-ret.derivative(v3, p3)
    # Independent real directional derivative, exact on cubics by extrapolation.
    step = evaluate(tr.TRIPLES, p3, a)

    def change(h):
        right = evaluate(tr.TRIPLES, v3, a+h*step)
        left = evaluate(tr.TRIPLES, v3, a-h*step)
        return (right-left)/(2*h)

    expected = evaluate(ret.f.FIFTH, direct, a)-(4*change(.5)-change(1.))/3
    actual = evaluate(ret.f.FIFTH, v5, a)
    np.testing.assert_allclose(actual, expected, rtol=1.e-12, atol=1.e-12)


def test_quintic_carrier_phases_and_full_bounds():
    rng = np.random.default_rng(615)
    u = np.array([.43, .71, .56])
    keys = ret.f.FIFTH
    rates = rng.normal(size=(60, 3))+1j*rng.normal(size=(60, 3))
    matched = np.array([tr.frequency(tr.CENTERS, q) == tr.CENTERS for q in keys])
    terms = ret.phases(u, [(keys, rates)])
    bounds = ret.bounds(terms)
    for phi in rng.normal(size=(12, 3)):
        a = u*np.exp(1j*phi)
        actual = evaluate(keys, rates, a)/a
        fourier = sum(col*np.exp(1j*(i*(phi[0]-phi[2])+j*(phi[1]-phi[2])))
                      for (i, j), col in terms.items())
        np.testing.assert_allclose(fourier, actual, atol=1.e-13)
        assert np.all(actual.real >= bounds["lower"]) and np.all(actual.real <= bounds["upper"])
        psi = 2*phi[2]-phi[0]-phi[1]
        expected = (evaluate(keys, matched*rates, a)/a).real
        reduced = (bounds["center"]+bounds["matched_cos"]*np.cos(psi)
                   +bounds["matched_sin"]*np.sin(psi))
        np.testing.assert_allclose(reduced, expected, atol=1.e-13)
