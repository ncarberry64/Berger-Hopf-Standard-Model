"""Recover the target from Maxwell evolution and verify its current and work costs."""
from fractions import Fraction as Q
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import redistribution_current as study

LAM = 1/(32*pi**2)
GRAM = np.diag([3/4, 2/3])
DIPOLE = .999999998


@pytest.mark.parametrize("n,b", [(12, .5), (15, -.3), (12, 0.)])
def test_recover_potential_from_current_and_gauss(n, b):
    curl = np.diag([0., -3.])

    def solve(t, state):
        _, _, _, _, j = study.components(t, n, b, DIPOLE)
        a, d, magnetic = state.reshape(3, 2)
        return np.r_[-d, curl@magnetic-LAM*np.array(j), -curl@d]

    grid = np.linspace(0., 1., 47)
    initial = [0., 0., -4*LAM*DIPOLE/3, 0., 0., 0.]
    sol = solve_ivp(solve, (0., 1.), initial, method="DOP853", rtol=2.e-11, atol=2.e-15,
                    t_eval=grid)
    assert sol.success
    for t, state in zip(grid, sol.y.T):
        a, d, magnetic, rho, j = study.components(t, n, b, DIPOLE)
        np.testing.assert_allclose(state, np.r_[a, d, magnetic], atol=1.e-12)
        assert -3*state[2] == pytest.approx(LAM*rho, abs=3.e-12)
        assert -DIPOLE*2*pi*n*np.sin(2*pi*n*t) == pytest.approx(.75*j[0], abs=1.e-12)
    np.testing.assert_allclose(sol.y[:, -1], initial, atol=1.e-12)


@pytest.mark.parametrize("b", [-.5, 0., .5])
def test_stress_and_power_for_entire_excursion(b):
    n = 12
    def data(t):
        _, d, magnetic, _, j = study.components(t, n, b, DIPOLE)
        energy = (d@GRAM@d+magnetic@GRAM@magnetic)/(2*LAM)
        return energy, j@GRAM@d
    grid = np.arange(1024)/1024
    energy, power = np.array([data(t) for t in grid]).T
    rate = np.fft.ifft(2j*pi*np.fft.fftfreq(len(grid), 1/len(grid))*np.fft.fft(energy)).real
    np.testing.assert_allclose(rate, -power, atol=2e-13)
    expected = .5+8/9*b*b*(1+45/(8*(2*pi*n)**2))
    assert np.mean(energy)/energy[0] == pytest.approx(expected, abs=1e-14)
    assert .5 <= expected < .723
    assert abs(np.mean(power)) < 1.e-14


def test_spectral_envelope_and_charge_capacity():
    photon, error, gap = study.rank_bound()
    assert photon < Q("6.1e-6") and error < Q("1.9e-5") and gap > Q("2.5e-6")
    assert study.rank_bound(48)[2] > gap
    for n in (12, 25):
        w = 2*pi*n
        for delta in (-6.001, -1., 0., 3., 6.001):
            t = np.linspace(0., 1., 251)
            part = lambda v: np.expm1(1j*v*t)/(1j*v)
            val = (part(delta+w)-part(delta-w))/(2j*w)
            assert np.max(abs(val)) <= 2/(w*w-37)
        j = study.components(.25/n, n, .5, DIPOLE)[4]
        assert abs(.75*j[0])-4 > 71
    with pytest.raises(ValueError):
        study.rank_bound(1)
    with pytest.raises(ValueError):
        study.components(0., 12, .51, 1.)


def test_extra_source_is_not_mistaken_for_a_material_prediction():
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    result = study.audit(*(json.loads((base/(k+".json")).read_bytes()) for k in
                           ("cycle", "recovery", "restoration", "induction", "parent_response",
                            "finite_surface")))
    assert result["field_returns"] and result["relative_degree_throughout_inverse_test"] == -1
    assert not any(result[key] for key in ("complete_recovery", "physical_prediction",
                                            "extra_current_supplied_by_parent"))
