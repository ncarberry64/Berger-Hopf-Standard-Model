"""Independent checks of endpoint inventory and work bounds."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi

from bhsm.systems import preparation_orbits as orbits

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/"artifacts"/"systems"/(name+".json")).read_bytes())


def test_inherited_angular_inventory():
    old = read("opposing_current")
    returning = read("returning_flow")
    result = orbits.audit(read("electron"), old, returning)
    assert result["inherited_absolute_deficit"] == pytest.approx(5.9995912883, abs=2.e-9)
    assert result["profile_work"]["conservative_lower"] > .035
    assert result["readout_work"]["conservative_lower"] > .018
    assert result["zero_work_abs_readout_part_below"] < abs(result["inherited_readout_part"])
    # Removing the orbit contribution reverses the sign at this charged state.
    eq = old["results"]["response"]["equilibria"]["inherited"]
    b = np.array(result["inherited_second_moments"])
    assert orbits.WEIGHT@b/(4*result["rigid_energy"]) == pytest.approx(
        result["inherited_readout_part"], abs=1.e-11)
    assert eq["signal"] < 0 < eq["signal"]-result["inherited_readout_part"]


def test_mean_gram_by_direct_radial_integration():
    # Diamond quadrature in (v,u) and explicit, unsummed position harmonics.
    x, w = np.polynomial.legendre.leggauss(20)
    v = (x[:, None]+1)/2
    u = (1-v)*x[None, :]
    weights = np.outer(w, w)*(1-v)/2
    width = np.sqrt((1-(v+u)**2)*(1-(v-u)**2))
    z = (v*v-u*u)[..., None]+width[..., None]*np.cos(2*np.pi*np.arange(17)/17)
    data = [np.sqrt(2*(j+1))*v*eval_jacobi(j, 0, 1, z).mean(axis=-1) for j in (1, 2, 3)]
    assert np.max(abs(np.array(data)-orbits.orbit(v, u))) < 1.e-13
    basis = np.stack([np.broadcast_to(v, u.shape), *data]).reshape(4, -1)
    gram = (basis*weights.ravel())@basis.T
    assert np.max(abs(gram-np.diag([1/6, 2/15, 3/35, 4/63]))) < 1.e-13


def test_rigid_initial_state_and_signed_inventories():
    x, w = np.polynomial.legendre.leggauss(18)
    c = 144*np.pi**2
    for sign in (-1, 1):
        v = sign*(x[:, None]+1)/2
        u = (1-abs(v))*x[None, :]
        weight = np.outer(w, w)*(1-abs(v))/4
        intensity = c+30*(v-u)
        assert np.sum(weight*abs(v)*intensity) == pytest.approx(c/6+sign*5/2, abs=1.e-10)


def test_concavity_and_doppler_jacobian():
    initial = np.array([12., 43.])
    for fraction in (0., .25, .75, 1.):
        mixed = initial*(1-fraction)+initial[::-1]*fraction
        ratio = np.array([1.37, .84])
        momentum = 1/ratio
        arrival = mixed*ratio**4
        volume = ratio**-3
        assert volume@(momentum*arrival) == pytest.approx(sum(initial), abs=1.e-13)
        change = volume@(arrival**.75)-sum(initial**.75)
        if fraction in (0., 1.):
            assert abs(change) < 1.e-12
        else:
            assert change > 0.


@pytest.mark.parametrize("direction", [orbits.PROFILE, -.020*orbits.WEIGHT, .013*orbits.WEIGHT])
def test_lower_witness(direction):
    target = np.array([7.8, 2.3, 1.5])
    floor = orbits.dual_gain(144*np.pi**2, target, direction)
    value = orbits.numerical_gain(144*np.pi**2, target, direction, 64)
    assert floor < value < floor+.001
    with pytest.raises(ValueError):
        orbits.penalty(144*np.pi**2, 100*direction)
