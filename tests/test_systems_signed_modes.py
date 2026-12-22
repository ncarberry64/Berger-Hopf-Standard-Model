"""Independent positive-state contractions on the round-slice symbol."""
import pytest
import sympy as sp

from bhsm.systems.signed_modes import audit, invert


def sample(level, sign=1):
    p = sp.Rational(2*level+3, 2)
    energy = sp.sqrt(4+p*p)
    # Use the normalized positive-state projector, including its off-diagonal.
    h = 2*sp.Matrix([[0, 1], [1, 0]])
    z = sp.diag(1, -1)

    def shift(q):
        state = (sp.eye(2)+(h+q*z)/energy)/2
        perturbation = sp.Matrix([[7+q, 3-2*sign*sp.I], [3+2*sign*sp.I, -3-q]])
        return sp.simplify(sp.trace(state*perturbation))
    return level, shift(p), shift(-p)


def test_three_signed_levels_and_independent_fourth():
    rows = [sample(n) for n in (1, 0, 2, 3)]
    assert rows == [sample(n, -1) for n in (1, 0, 2, 3)]
    recovered = invert(2, 1, rows)
    assert recovered == dict(identity=2, mass_axis=3, orthogonal_axis=None, chiral_axis=5,
                             momentum_factor=1, rest_change=5, rest_momentum_change=-5,
                             inertia_change=-1, extra_levels_checked=1)
    assert audit()["moment_and_lapse_changes_for_opposite_hidden_terms"] == [["0", "7"], ["2", "3"]]


def test_two_level_ambiguity():
    m = 2
    energies = [sp.sqrt(4+sp.Rational(2*n+3, 2)**2) for n in range(3)]
    a, b, c = energies
    correction = lambda t: (t-a)*(t-b)
    assert correction(a) == correction(b) == 0
    assert correction(c) > 0 and correction(m) > 0
    assert sp.simplify(correction(m)/m-(2*m-a-b)) != 0
    with pytest.raises(ValueError, match="three"):
        invert(m, 1, [sample(0), sample(1)])


def test_even_and_odd_rejections():
    rows = [sample(n) for n in range(3)]
    n, p, m = sample(3)
    with pytest.raises(ValueError, match="odd"):
        invert(2, 1, rows+[(n, p+1, m-1)])
    with pytest.raises(ValueError, match="quadratic"):
        invert(2, 1, rows+[(n, p+1, m+1)])
    with pytest.raises(ValueError, match="repeated"):
        invert(2, 1, rows+[rows[0]])
    with pytest.raises(ValueError, match="positive"):
        invert(0, 1, rows)
