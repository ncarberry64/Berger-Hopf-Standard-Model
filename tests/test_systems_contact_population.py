"""History constraints and an independent integration of the matched third moment."""
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import eval_legendre

from bhsm.systems import contact_population, encapsulation_contact
from bhsm.systems.selection_rays import intensity
from scripts import bhsm_reciprocal_flow as entry


def test_equal_inventory_and_hidden_moment():
    raw = entry.inputs()
    a, state = encapsulation_contact.build(raw["electron"], raw["circulation"])
    bath = 4.5/a.lam
    alt, info = contact_population.matched(state[3], bath, 96)
    d = info["coefficient"]
    assert 75.17 < d < 75.19 and info["floor"] > 184
    x, w = leggauss(74)
    p, q = x[:, None], x[None, :]
    X, Y = (p+q)/2, (p-q)/2
    f = bath-state[3].signed(X, Y)
    h = bath-alt.signed(X, Y)
    delta = h-f
    np.testing.assert_allclose(w@(h**.75-f**.75)@w/4, 0., atol=2.e-13)
    np.testing.assert_allclose(delta+delta[::-1, ::-1], 0., atol=1.e-12)
    np.testing.assert_allclose(h, h[::-1], atol=1.e-12, rtol=0)
    np.testing.assert_allclose(w@(delta*eval_legendre(3, q))@w/4, d/7, atol=1.e-11)
    for u in (np.ones_like(q), q, p, p*q, p**2, q**2):
        assert abs(w@(delta*u)@w/4) < 1.e-11
    for test, value in ((p, 0.), (q, -10.), (eval_legendre(2, p), -9.99472315449)):
        np.testing.assert_allclose(w@(h*test)@w/4, value, rtol=0, atol=2.e-9)
    assert w@((.5*(f+h))**.75-f**.75)@w > 0.


def test_nonresonance_identity_and_primitive_diamond():
    # A candidate resonance is a constant linear dependence among the columns.
    # Test at fixed generic points, independently of the leading-degree proof.
    raw = entry.inputs()
    a, state = encapsulation_contact.build(raw["electron"], raw["circulation"])
    bath = 4.5/a.lam
    alt, _ = contact_population.matched(state[3], bath, 80)
    x = np.array([.1, -.45, .2, .03, -.28, .68])
    y = np.array([.32, -.18, -.4, -.55, .31, .06])
    for f, fx, fy in (intensity(state[3], bath, x, y), alt.directional_intensity(bath, x, y)):
        assert np.linalg.matrix_rank(np.array([4*f+x*fx+y*fy, -fx, -fy])) == 3
    # Cycles of the torus include the simultaneous half turn.
    basis = np.array([[1., 0, 0], [0, 1., 0], [.5, .5, .5]])
    for v in [[1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, -1]]:
        dual = basis@v
        assert np.all(dual == np.rint(dual)) and np.gcd.reduce(dual.astype(int)) == 1
