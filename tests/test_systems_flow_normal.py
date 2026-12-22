"""Independent in-place pushforward, derivative, and pole checks."""
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems.flow_normal import audit, coefficients, spread


def saved():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/knot_response.json").read_bytes())


def direct(eps, dressed):
    # Work in the destination coordinate y, with x=atan(exp(-eps)*tan(y)).
    # Complex steps differentiate the actual half-density at fixed epsilon.
    y, w = np.polynomial.legendre.leggauss(64)
    y, w = (y+1)*pi/4, w*pi/4

    def amplitude(a):
        x = np.arctan(np.exp(-eps)*np.tan(a))
        dx = np.exp(-eps)*(np.cos(x)/np.cos(a))**2
        F = (2*x+np.sin(2*x))/pi
        weight = np.sqrt(15/(2*pi))*(1-F**2) if dressed else 2/np.sqrt(pi)
        return weight*np.cos(x)*np.sqrt(dx)

    value = amplitude(y)
    slope = amplitude(y+1.e-20j).imag/1.e-20
    assert w@(value**2) == pytest.approx(1., abs=5.e-14)
    return w@(slope**2)-.25, w@((value*np.tan(y))**2)


@pytest.mark.parametrize("dressed", [False, True])
def test_destination_coordinate_normal_form(dressed):
    for eps in (-.47, 0., .32):
        np.testing.assert_allclose(spread(eps, dressed), direct(eps, dressed), atol=1.e-12, rtol=0.)
    step = 1.e-5
    derivative = (direct(step, dressed)[0]-direct(-step, dressed)[0])/(2*step)
    _, a, b, _ = coefficients(dressed)
    assert derivative == pytest.approx(2*(b-a), abs=1.e-8)


def test_broadening_sign_and_inverse_conditions():
    old = saved()
    data = audit(old)
    assert str(data["bare_normal_rate"]) == "0"
    assert float(data["dressed"]["normal_rate"]) < -3.643
    slopes = []
    for name, row in data["inverse_loads"].items():
        load = old["results"]["parent_support"]["normal"]["rows"][name]
        slope = float(row["required_dE_dN_if_only_missing_term"])
        slopes.append(slope)
        assert abs(slope*float(data["dressed"]["normal_rate"])+
                   float(load["outward_broadening_energy_derivative"])) < 1.e-9
    assert min(slopes) > 0 and max(slopes) > 3*min(slopes)
    assert not data["new_energy_coefficient_selected"]
    old["results"]["parent_support"]["normal"]["rows"]["e"]["outward_broadening_energy_derivative"] = "0"
    with pytest.raises(ValueError, match="positive saved load"):
        audit(old)


def test_optional_squared_ground_and_pressure():
    control = audit(saved())["optional_squared_angular_comparison"]
    nu = float(control["ground_exponent"])
    assert nu*(nu-1) == pytest.approx(2.25)
    assert float(control["combined_rate"]) == pytest.approx(-3.033741963)
    assert float(control["undressed_preimage_exponent"]) < -.5
    assert float(control["ground_radial_stress_after_volume_division_exponent"]) < 0
    x = np.linspace(.2, 1.5, 17)
    c = np.cos(x)
    g = c**nu
    derivative = -nu*np.tan(x)*g
    second = nu*((nu-1)*np.tan(x)**2-1)*g
    pressure = derivative**2-g*second
    np.testing.assert_allclose(pressure, nu*c**(2*nu-2), rtol=1.e-8)
    np.testing.assert_allclose(-second+(2.25/c**2-.25)*g, (nu**2-.25)*g, atol=2.e-9)
