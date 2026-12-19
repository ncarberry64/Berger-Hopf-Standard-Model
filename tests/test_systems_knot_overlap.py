"""Check the magnetic cross term by integrating two translated Hopf fields in space."""
import numpy as np
import pytest
from numpy.polynomial.legendre import leggauss

from bhsm.systems.knot_spacing import overlap


EX, EY, EZ = np.eye(3)


def seed(points, axis, hand):
    """Real-space Hopf profile with unit length, evaluated pointwise."""
    r2 = np.sum(points*points, axis=-1, keepdims=True)
    dot = np.sum(points*axis, axis=-1, keepdims=True)
    numerator = (1-r2)*axis+2*points*dot+2*hand*np.cross(axis, points)
    return 12*numerator/(1+r2)**3


def integrate(delta, n1, n2, hand1=1, hand2=1, order=56):
    """Gauss integration on R³, about the midpoint in the separation frame."""
    d = np.array(delta, dtype=float)
    z = d/np.linalg.norm(d) if np.any(d) else EZ
    x = np.cross(z, EX if abs(z[0]) < .7 else EY)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    nodes, weights = leggauss(order)
    r = np.tan(np.pi/4*(1+nodes))
    dr = np.pi/4*(1+r*r)
    u = nodes[:, None, None]
    phi = 2*np.pi*np.arange(8)[:, None]/8
    # At fixed r and polar cosine the denominators are independent of azimuth.
    # The product has angular degree at most four, so eight directions suffice.
    unit = u*z+np.sqrt(1-u*u)*(x*np.cos(phi)+y*np.sin(phi))
    mid = np.array([.8, -.6, .25])
    points = mid+r[:, None, None, None]*unit
    b1 = seed(points-(mid+d/2), n1, hand1)
    b2 = seed(points-(mid-d/2), n2, hand2)
    inner = np.sum(b1*b2, axis=-1).mean(axis=-1)
    return 2*np.pi*np.einsum('i,j,ij->', weights*dr*r*r, weights, inner)/(18*np.pi**2)


def predicted(delta, n1, n2, h1=1, h2=1):
    return overlap(tuple(delta), tuple(n1), tuple(n2), h1, h2)


def test_coincident_energy_and_perpendicular_axes():
    for a, b, expected in [(EX, EX, 1), (EX, EY, 0), (EZ, -EZ, -1)]:
        assert integrate(0*EZ, a, b) == pytest.approx(expected, abs=1e-13)
        assert overlap(tuple(0*EZ), tuple(a), tuple(b)) == pytest.approx(expected, abs=1e-13)


@pytest.mark.parametrize("h1,h2", [(1, 1), (-1, -1), (-1, 1), (1, -1)])
def test_skew_fields_general_separation_and_interchange(h1, h2):
    delta = np.array([.71, -.82, 1.65])
    a, b = np.array([2, 3, -6])/7, np.array([1, -2, 2])/3
    direct = integrate(delta, a, b, h1, h2)
    assert abs(direct) > .05 if h1 == h2 else abs(direct) < 1e-13
    assert predicted(delta, a, b, h1, h2) == pytest.approx(direct, abs=1e-13)
    assert predicted(-delta, b, a, h2, h1) == pytest.approx(direct, abs=1e-13)
    # A common rotation keeps the same cross term.
    rot = np.roll(np.eye(3), 1, axis=0)
    assert predicted(rot@delta, rot@a, rot@b, h1, h2) == pytest.approx(direct, abs=1e-13)


def test_chiral_term_uses_first_center_minus_second():
    d = EZ/2
    direct = integrate(d, EX, EY)
    assert direct > .48
    for delta, hand, expected in ((d, 1, direct), (-d, 1, -direct), (d, -1, -direct)):
        assert integrate(delta, EX, EY, hand, hand) == pytest.approx(expected, abs=1e-13)
        assert predicted(delta, EX, EY, hand, hand) == pytest.approx(expected, abs=1e-13)


def test_fixed_transverse_minimum_and_same_spacing_longitudinal_control():
    assert abs(integrate(np.sqrt(2)*EZ, EX, EX)) < 1e-13
    assert abs(predicted(np.sqrt(2)*EZ, EX, EX)) < 1e-13
    for axis, value in ((EX, -1/16), (EZ, 1/8)):
        assert integrate(2*EZ, axis, axis) == pytest.approx(value, abs=1e-13)
        assert predicted(2*EZ, axis, axis) == pytest.approx(value, abs=1e-13)
    for length in (1.95, 2.05):
        assert integrate(length*EZ, EX, EX) > -1/16
        assert predicted(length*EZ, EX, EX) > -1/16


def test_free_axes_at_the_fixed_transverse_minimum():
    # Determine the full coupling from the field integrals, including skew terms.
    axes = np.eye(3)
    coupling = np.array([[integrate(2*EZ, a, b) for b in axes] for a in axes])
    left, values, right = np.linalg.svd(coupling)
    assert np.allclose(values, [np.sqrt(5)/16, np.sqrt(5)/16, 1/8], atol=1e-13, rtol=0)
    a, b = left[:, 0], -right[0]
    assert integrate(2*EZ, a, b) == pytest.approx(-values[0], abs=1e-13)
    assert predicted(2*EZ, a, b) == pytest.approx(-values[0], abs=1e-13)
    assert -values[0] < -1/16
