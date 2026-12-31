"""Independent variations of the two localized material terms on the join."""
import json
from math import cos, exp, pi, sin, tan
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems import parent_material as pm


def records():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((path/(name+".json")).read_bytes())
            for name in ("finite_surface", "flow_support", "knot_response")]


def integral(fn, low=0, high=pi/2):
    return quad(fn, low, high, epsabs=1.e-14, epsrel=3.e-13)[0]


def test_absolute_energies_and_derivatives():
    """Integrate the full join coordinate, move the radial metric and renormalize."""
    x, w = roots_legendre(96)
    chi, w = (x+1)*pi/4, w*pi/4
    for R, k in ((.8, .05), (2., 1.), (4., 3.)):
        eta, rot, direct, response = pm.energies(R, k)
        assert eta > 455000000*rot
        for mode in (0, 1, 3):
            def energy(t):
                def radial(y):
                    return exp(t*cos(4*mode*y))
                def load(y):
                    return sin(y)**2*cos(y)**2*radial(y)
                norm = integral(load)
                label = np.array([integral(load, 0, y)/norm for y in chi])
                stretch = np.array([radial(y) for y in chi])
                mu = ((2*pi**2)**2*R**7*w*np.sin(chi)**3*np.cos(chi)**3*stretch
                      *4*label*(1-label))
                X = (6+1/stretch**2)/R**2
                return np.array([mu@(k*X/2+X**4/8), 1/(8*(mu@(k+X**3)))])

            np.testing.assert_allclose(energy(0), (eta, rot), rtol=2.e-12)

            def shape_work(y):
                F = (2*y+sin(2*y))/pi
                tail = integral(lambda u: cos(u)**3*(2*u+sin(2*u))/pi, y)
                shape = cos(y)**3*(1-F*F)
                moved = (4*cos(y)**2/pi)*(tail-pm.shape()[1])
                return np.array([shape, moved])*cos(mode*(pi-2*y))

            moments = [integral(lambda y: shape_work(y)[i]) for i in range(2)]
            derivative = (energy(-2.e-5)-energy(2.e-5))/4.e-5
            assert sum(derivative) == pytest.approx(direct*moments[0]+response*moments[1],
                                                    abs=2.e-8*eta)
            # The tiny rotational term has its own finite-difference check.
            direct_rot = rot*(1-6/(7*(1+k*(R*R/7)**3)))
            derivative_rot = (direct_rot*moments[0]-2*rot*moments[1])/pm.shape()[0]
            assert derivative[1]/rot == pytest.approx(derivative_rot/rot, abs=3.e-8)


@pytest.mark.parametrize("bend", [0., .2, -.3])
def test_return_tail_from_deformed_label(bend):
    """Compare actual tails on regular non-identity eta choices."""
    def W(r):
        f = r/2+bend*sin(2*r)/4
        return cos(f)**2*sin(f)**2
    norm = integral(W)
    tau = lambda r: W(r)/norm
    t = (1+bend)**2/(4*norm)

    def g(r):
        h = integral(tau, 0, r)
        return (15/8)*(h*(2-h))**2

    zeta = integral(lambda r: tau(r)*g(r)/sin(r))
    rho = .0005
    q = lambda r: g(r)*cos(r)/(zeta*sin(r)**2)
    pressure = integral(lambda r: tau(r)*q(r), 0, rho)/rho**7
    carrier = tau(rho)*integral(q, 0, rho)/rho**7
    np.testing.assert_allclose([pressure, carrier, pressure-carrier],
                               pm.pole_coefficients(t, zeta), rtol=2.e-6)


def test_inverse_conditions_and_rejection():
    args = records()
    report = pm.audit(*args)
    a, b = map(float, report["inverse_coefficients_per_trace"].values())
    weight, complement, moment, zeta = pm.shape()
    beta = lambda y: 15/(2*pi*zeta)*cos(y)*(1-((2*y+sin(2*y))/pi)**2)**2
    assert a*weight == pytest.approx(integral(lambda y: y*beta(y)*tan(y)))
    assert -b*complement == pytest.approx(moment)
    assert not report["material_channel_sufficient"]
    assert not report["full_parent_geometry_excluded"]
    args[0]["results"]["return"]["combined_radial_order_per_depth"] = 6
    with pytest.raises(ValueError):
        pm.audit(*args)
