"""Independent cut integrals and saved first-entry diagnostics."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi

from bhsm.systems import equilibrium_limit as eq
from bhsm.systems.cycle_beat import matched
from bhsm.systems.organize_flow import environment
from bhsm.systems.preparation_force import Stresses
from bhsm.systems.recirc_loop import T


@pytest.fixture(scope="module")
def setup():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    e = json.loads((root/"electron.json").read_bytes())
    record = json.loads((root/"motion_history.json").read_bytes())
    return e, record, environment(e, 5, 7, 10)


def test_launch_angular_derivative(setup):
    _, _, layer = setup
    m = layer.loop
    x, left, right, v = matched(layer)
    a, _ = layer.shifted(layer.sources(x)[2], m.bulk@left, m.bulk@right, v)
    assert eq.first_field() == Fraction(-721, 117)
    # Perform the one-dimensional cut integral, integrating the directions analytically.
    r, w = np.polynomial.legendre.leggauss(19)
    y = ((1+r)/2)**2
    gradient = sum(b*np.sqrt(2*(j+1))*(j+2)*eval_jacobi(j-1, 1, 2, 2*y-1)
                   for j, b in enumerate(a, 1))
    slope2 = (w/6)@(y**2*(1-y)*gradient**2)
    launch = eq.onset(layer, .25)
    assert abs(slope2-launch["angular_derivative"]**2) < 1.e-10
    assert abs(.375*slope2/(3*T)-launch["cubic_angular_loss"]) < 1.e-12


def test_launch_shear_derivative(setup):
    _, _, layer = setup
    x = matched(layer)[0]
    p = Stresses(layer, subtract_reference=False).evaluate(x, np.zeros(4))[0]
    r, w = np.polynomial.legendre.leggauss(13)
    y = ((1+r)/2)**2
    shape = np.sqrt(14)*(5*(2*y-1)**2-1)/4
    gamma = 6/layer.loop.scale**2
    acceleration2 = 3*gamma*(w@(y*(1-y)*(p[1]+shape*p[3])**2))
    launch = eq.onset(layer, .25)
    assert abs(acceleration2-launch["shear_acceleration"]**2) < 1.e-9
    assert abs(.375*acceleration2/(20*T)-launch["quintic_shear_loss"]) < 1.e-12


def test_closed_model_and_adjacent_windows(setup):
    e, record, _ = setup
    result = eq.audit(e, record)
    assert result["launch"]["energy"] < 14 < result["radius_nine_energy_floor"]
    assert result["saved"]["count"] == result["saved"]["positive"] == 431
    assert result["saved"]["minimum_ends"] == 800
    rows = {r["turn"]: r for r in record["periods"]}
    for k, name in ((800, "minimum"), (864, "last_pair")):
        assert abs(rows[k-2]["live"]-rows[k]["live"]-result["saved"][name]) < 2.e-8
    assert not result["physical_prediction"] and not result["permanent_separation_proved"]


def test_cannot_zero_multiplier_or_skip_flights(setup):
    e, record, _ = setup
    saved = record["restart"]
    edited = dict(saved, model=dict(saved["model"], eps=.5))
    with pytest.raises(ValueError, match="invertible scattering"):
        eq.audit(e, dict(record, restart=edited))
    with pytest.raises(ValueError, match="adjacent"):
        eq.windows(record["periods"][::2])
