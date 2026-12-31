"""Measure both stationary observables in the same moving frame."""
from fractions import Fraction

import numpy as np
import pytest

from bhsm.systems import electron_observer as eo
from bhsm.systems.encapsulation_contact import build
from scripts.bhsm_deformation import inputs


@pytest.fixture(scope="module")
def saved():
    data = inputs()
    stationary = build(data["electron"], data["circulation"])
    profile = eo.ep.audit(data, stationary)
    return stationary, profile["markers"]["flow"], eo.audit(stationary, profile)


def test_orthonormal_frame(saved):
    _, marker, report = saved
    at = report["at_marker"]
    b, g = at["beta"], at["lorentz"]
    np.testing.assert_allclose([b, g], [.9999661753334, 121.582736], rtol=1.e-8)
    k = np.asarray(at["direction"])
    boost = np.eye(3)
    boost[0, 0] = g
    boost[1:, 0] = boost[0, 1:] = -b*g*k
    boost[1:, 1:] += (g-1)*np.outer(k, k)
    eta = np.diag([-1., 1., 1.])
    np.testing.assert_allclose(boost@eta@boost.T, eta, atol=1.e-10)
    s = marker["scale"]
    current = np.array([marker["signed_charge"], *at["current"]])
    stress = np.array(marker["optical_pressure"])
    stress[0, 0] = marker["optical_density"]
    stress[1:, 0] = stress[0, 1:] = at["ray_momentum"]
    np.testing.assert_allclose((boost@stress@boost.T)[0, 0]/s**4, at["boosted_energy"])
    assert abs((boost@current)[0]/s**3) < 1.e-10 and abs(at["boosted_charge"]) < 1.e-10
    assert current@eta@current > 0
    np.testing.assert_allclose(s*np.sqrt(1-b*b), at["clock_per_R_dtau"])


def test_causal_constituent_currents(saved):
    (a, state), marker, report = saved
    f, j1, j2, _, _ = a.sources(state[-1])
    y = marker["y"]
    legs = []
    for h in (y, 1-y):
        rho, j, k = [eo.ep._fit(a.y, z, a.field_order)(h) for z in (f, j1, j2)]
        current = np.sqrt([h, 1-h])*[j, k]
        assert rho >= np.linalg.norm(current)
        legs.append((rho, current))
    np.testing.assert_allclose(legs[0][0]-legs[1][0], marker["signed_charge"])
    np.testing.assert_allclose(legs[0][1]+legs[1][1][::-1], report["at_marker"]["current"])


def test_no_common_maximum(saved):
    stationary, _, report = saved
    at, other = report["at_marker"], report["distinct_extremum"]
    assert other["boosted_gradient"] > 6000*at["boosted_gradient"]
    assert other["boosted_charge"] < -800 and .10006 < other["y"] < .10008
    assert not report["simultaneous_marker"] and not report["physical_prediction"]
    offset, density, q, j = eo._fits(stationary)
    s = 1+offset
    y = np.linspace(0., 1., 1001)
    w = eo.W
    # Differentiate the proper signed slope at fixed beta first.
    def numerator(n):
        g = s*n.deriv()-4*s.deriv()*n
        return (s*(w.deriv()*g+2*w*g.deriv())-12*w*g*s.deriv())(y)
    h0, h1, h2 = map(numerator, density)
    eliminated = h0*j(y)**2+h1*q(y)*j(y)+h2*q(y)**2
    bounds = report["certificate"]
    assert np.min(j(y)) >= bounds["hopf_current_lower"] > .37
    assert np.max(eliminated) <= bounds["eliminated_upper"] < -.42


def test_bernstein_bound():
    # -x^2 with x=2y-1 has its maximum at the subdivision point.
    half = Fraction(1, 2)
    polynomial = [-half, Fraction(0), -half]
    assert eo._upper(polynomial, depth=0) == 1
    assert eo._upper(polynomial, depth=1) == 0
    assert eo._upper(polynomial+[half], order=2) == half
