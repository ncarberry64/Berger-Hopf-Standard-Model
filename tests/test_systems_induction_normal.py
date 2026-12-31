"""Checks on the displaced state, static limit and direct causal time evolution."""
import json
from pathlib import Path

import numpy as np
import pytest
from numpy.polynomial.legendre import legval
from scipy.integrate import quad, solve_ivp

from bhsm.systems import induction_normal as study


def records():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((path/(name+".json")).read_bytes())
            for name in ("induction", "parent_response", "finite_surface", "knot_response")]


def test_actual_transport_and_squared_form():
    zeta = float(records()[2]["results"]["return"]["zeta"])
    h = .0001
    pi = np.pi

    def displaced(a):
        def terms(x):
            y = np.arctan(np.sinh(np.arcsinh(np.tan(x))+a))
            F = (2*x+np.sin(2*x))/pi
            g = np.sqrt(15/(2*pi))*np.cos(x)*(1-F*F)
            return g*g/np.cos(y)*(np.cos(y)*legval(np.sin(y), [0, 0, 0, 1]))
        return quad(terms, -pi/2, pi/2, epsabs=1.e-13)[0]/(2*zeta*np.cosh(a))

    def cost(a):
        def gradient(y):
            x = np.arctan(np.sinh(np.arcsinh(np.tan(y))-a))
            c, s = np.cos(x), np.sin(x)
            jac = c/np.cos(y)
            F = (2*x+np.sin(2*x))/pi
            L = 1-F*F
            g = c*L
            dg = -s*L-8*F*c**3/pi
            return jac*(dg*jac+.5*g*(np.tan(y)-np.tan(x)*jac))**2
        return quad(gradient, -pi/2, pi/2, epsabs=1.e-12)[0]*15/(4*pi)

    assert (displaced(h)-displaced(-h))/(2*h) == pytest.approx(study.odd_system()[2][1], abs=1.e-7)
    assert (cost(h)-2*cost(0)+cost(-h))/h**2 == pytest.approx(study.normal_curvature(), abs=2.e-6)


def test_memory_coefficient_from_frequency_response():
    K, M, f = study.odd_system(10)
    gamma, held = .1, 7.
    _, _, mass = study.response((K, M, f), gamma, held)

    def stiffness(z):
        return held-gamma*f@np.linalg.solve(K-z*M, f)

    h = .001
    assert (stiffness(-h)-stiffness(h))/(2*h) == pytest.approx(mass, rel=1.e-7)
    with pytest.raises(ValueError):
        study.response((K, M, f), gamma, .001)


@pytest.mark.parametrize("case", ["e", "joint"])
def test_time_domain_after_release(case):
    data = records()[3]["results"]["parent_support"]["normal"]["rows"][case]
    held = float(data["curvature_with_fields_held"])
    gamma = float(data["field_source_norm"])
    K, M, f = study.odd_system(9)
    omega2, weights, _ = study.response((K, M, f), gamma, held)
    start = -np.sqrt(gamma)*np.linalg.solve(K, f)
    force = np.sqrt(gamma)*f

    def rhs(_, state):
        q, v = np.split(state, 2)
        displacement = -(q@force)/held
        return np.r_[v, np.linalg.solve(M, -K@q-force*displacement)]

    t = np.linspace(0, 1.5, 121)
    result = solve_ivp(rhs, (0, 1.5), np.r_[start, 0*start], t_eval=t, rtol=2.e-10, atol=1.e-12)
    assert result.success
    q, v = np.split(result.y, 2)
    observed = -(force@q)/held
    np.testing.assert_allclose(observed, weights@np.cos(np.outer(np.sqrt(omega2), t)), atol=1.e-10)
    energy2 = np.sum(v*(M@v)+q*(K@q), axis=0)-held*observed**2
    np.testing.assert_allclose(energy2, energy2[0], rtol=1.e-8)
    assert abs(observed).max() < .06 and observed[40] < 0


def test_audit_and_separate_launch():
    row = study.audit(*records())
    assert not row["antipodal_launch_field_memory_identified"]
    assert not row["physical_inertia_derived"]
    assert all(float(v["first_squared_frequency"]) > 11.16 for v in row["rows"].values())
