"""Independent integral, current and null-contraction checks for unequal factors."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import binding_clock as bc


@pytest.fixture(scope="module")
def profile():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    mu, lam = bc.constants(json.loads(path.read_bytes()))
    beta = mu/lam
    return beta, bc.EDGE, 3*bc.EDGE/4, *bc.solve(beta, tolerance=1.e-12)


def test_clock_weighted_state_and_return_have_unit_norm(profile):
    beta, a, b, layer, collar = profile
    x, w = roots_legendre(120)
    core = lambda y: np.exp(layer(y)[1])
    def occupation(y):
        mass, u = collar(y)
        t = (y-b)/(a-b)
        return (1-bc.ramp(t))*np.exp(u)+bc.slope(t)*mass/(a-b)
    def integrate(f, lo, hi):
        return (hi-lo)/2*w@f((hi-lo)/2*x+(hi+lo)/2)
    end = b*np.exp(collar(b)[1])
    band = integrate(core, a, .5)
    assert .99098 < 2*band < .991
    assert abs(end+integrate(lambda y: np.exp(collar(y)[1]), b, a)+band-.5) < 1.e-9
    assert abs(end+integrate(occupation, b, a)-.5) < 1.e-9


def test_null_contraction_from_finite_differences(profile):
    beta, a, b, layer, collar = profile
    y, h = (a+b)/2, 1.e-6
    nm, n, np1 = np.exp(-collar(np.array([y-h, y, y+h]))[1])
    lap = (bc.radial(y+h/2)*(np1-n)-bc.radial(y-h/2)*(n-nm))/h**2
    assert abs(2+2*lap/(3*n)+541.802) < .05
    assert 4*beta*bc.radial(a)/(1-2*a) < .073
    assert 2*layer(a)[0] > .99


def test_outer_motion_continuity_pressure_and_density(profile):
    beta, a, b, layer, collar = profile
    rho = np.exp(collar(b)[1])
    y, h, t, dt = np.linspace(.01*b, .99*b, 50), 1.e-7, 1.7, 1.e-5
    def run(x, s):
        return bc.outer(x, s, rho, beta, a)
    scale, g, flow = run(y, t)
    assert np.all(g > 0) and np.all(scale > 1)
    assert np.all(3-2*(rho-g)/beta/scale > 2.26)
    assert np.max(rho*abs(flow)/(np.sqrt(bc.radial(y))*g)) < .000535
    residual = (run(y, t+dt)[1]-run(y, t-dt)[1])/(2*dt)
    residual += (run(y+h, t)[2]-run(y-h, t)[2])/(2*h)
    assert max(abs(residual)) < 1.e-9
    assert run(0., t)[2] == run(b, t)[2] == 0.
    assert run(0., np.pi)[0]**(-4) < run(0., 0.)[0]**(-4) == run(0., 2*np.pi)[0]**(-4)
