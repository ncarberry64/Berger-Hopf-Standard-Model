"""Check the independent bare variation and residual pressure without a label push."""
from fractions import Fraction as Q
import json
from pathlib import Path

from flint import arb, ctx
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems import redistribution_normal as study


def carrier(y):
    return 1-((2*y+np.sin(2*y))/np.pi)**2


def dressed(y, d):
    x = np.arctan(np.tan(y)/d)
    j = d/((d*np.cos(y))**2+np.sin(y)**2)
    return np.sqrt(15*j/(2*np.pi))*np.cos(x)*carrier(x)


@pytest.mark.parametrize("d", [1., .84])
def test_bare_variation_and_pressure_means(d):
    nodes, weights = roots_legendre(64)
    y, weights = (1+nodes)*np.pi/4, weights*np.pi/4
    Pi, chi = 2., .035
    shape = lambda z: np.cos(z)*np.cos(4*z)
    G = dressed(y, d)
    with ctx.workprec(160):
        state = study.Normal(arb(d))
        rows = [state.at(arb.pi()/2-arb(z), Pi, chi) for z in y]
    def column(key):
        return np.array([float(r[key]) for r in rows])
    U = column("missing_derivative")
    np.testing.assert_allclose(column("G"), G, atol=1.e-13)
    assert abs(weights@(G*G*U)) < 2.e-12
    assert weights@column("kinetic_pressure") == pytest.approx(
        2*chi*(float(state.N)+.25), abs=2.e-12)
    assert weights@column("required_pressure") == pytest.approx(Pi*float(state.W), abs=2.e-11)

    def energy(eps):
        def amplitude(z):
            return dressed(z, d)+eps*carrier(z)*shape(z)
        data = amplitude(y)
        gradient = amplitude(y+1.e-26j).imag/1.e-26
        norm = weights@(data*data)
        ruler = weights@(data*data/np.cos(y))/norm
        cost = weights@(gradient*gradient)/norm-.25
        return Pi*np.log(ruler)+chi*cost
    step = 1.e-5
    slope = (energy(step)-energy(-step))/(2*step)
    assert slope == pytest.approx(-2*weights@(G*carrier(y)*shape(y)*U), abs=2.e-9)


def test_pressure_gradient_and_direct_angular_tail():
    d, Pi, chi = .89, 1.1, -.03
    with ctx.workprec(112):
        state = study.Normal(arb(d))
        rho = .93
        def row(r):
            return {k: float(v) for k, v in state.at(arb(r), Pi, chi).items()}
        point = row(rho)
        left, right = row(rho-1.e-5), row(rho+1.e-5)
    tail = quad(lambda y: dressed(y, d)**2*np.tan(y)/np.cos(y),
                np.pi/2-rho, np.pi/2)[0]
    assert point["required_pressure"] == pytest.approx(Pi*tail/float(state.zeta), abs=1.e-12)
    def slope(key):
        return (right[key]-left[key])/2.e-5
    assert slope("residual_pressure") == pytest.approx(point["G"]**2*slope("missing_derivative"),
                                                        abs=2.e-9)


@pytest.mark.parametrize("log_width", ["-.2", "0"])
def test_pole_orders_and_subleading_angular_sign(log_width):
    with ctx.workprec(256):
        d = arb(log_width).exp()
        rho, chi = arb("1e-7"), arb(".03")
        state = study.Normal(d)
        point = state.at(rho, 1, chi)
        P8 = 160*d**9/(3*arb.pi()**3)
        assert abs(point["G"]**2/(P8*rho**8)-1) < arb("1e-12")
        assert abs(point["kinetic_pressure"]/(P8*rho**6)-4*chi) < arb("1e-12")
        assert abs(point["required_pressure"]/(P8*rho**7)-1/(7*state.zeta)) < arb("1e-12")
        U = point["missing_derivative"]
        assert abs((U-12*chi/rho**2)*rho+1/state.zeta) < arb("1e-6")


def test_endpoint_bound_and_saved_scope():
    for m in (3, 4):
        # At the borderline the critical power gives |z|² = 1/rho.
        exponent = m-Q(1, 2)
        assert study.threshold(m) == exponent*(exponent-1)
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    inputs = [json.loads((base/(name+".json")).read_bytes()) for name in
              ("cycle", "recovery", "restoration", "induction", "parent_response", "finite_surface")]
    precision = ctx.prec
    result = study.audit(*inputs)
    assert ctx.prec == precision
    assert not result["nonzero_stationary_state_with_only_these_two_readings"]
    assert not result["added_potential_selected"] and not result["physical_prediction"]
    with pytest.raises(ValueError):
        study.Normal(arb(0))
