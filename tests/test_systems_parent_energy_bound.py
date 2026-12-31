"""Independent checks of the linked-mode estimates without solving the old states."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from math import pi
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_legendre

from bhsm.systems import parent_energy_bound as bound
from bhsm.systems.circulation_moving import Linked


def data(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                       (name+".json")).read_bytes())


def test_rational_majorants_and_bad_domains():
    assert 3.14159 < float(bound._pi_lower()) < pi
    pins = bound.spatial_bounds(16)
    assert pins["contraction_ceiling"] < .108
    assert pins["spatial_gap_floor"] == 6.48
    with pytest.raises(ValueError, match="Maxwell bounds"):
        bound.spatial_bounds(1)
    for t, x in ((0, 1), (1, 1), (.1, 0), (.1, 2.1)):
        with pytest.raises(ValueError):
            bound.ratio_bound(t, x)


@pytest.mark.parametrize("order", [12, 20])
def test_current_and_matrix_bounds_without_eigenvectors(order):
    a = Linked(data("electron"), 5, order, grid=8*order+16)
    pins = bound.spatial_bounds(16)
    assert a.field_order == 2*order+7 <= pins["max_field_count"]
    y, w = a.y, a.w
    k = np.arange(a.field_order)
    jacobi = a.p/np.sqrt(2*(k+1))
    t = 2*y[:, None]-1
    np.testing.assert_allclose(2*y[:, None]*jacobi,
                               eval_legendre(k, t)+eval_legendre(k+1, t), atol=3.e-13)
    assert np.max(abs(np.sqrt(y[:, None])*jacobi)) <= 1.+1.e-12
    # Test the radial reduction including the adjoined mass columns.
    M = np.roll(np.eye(2*a.m), a.m, axis=0)
    free = a.free-a.mu*M
    assert np.linalg.svd(free, compute_uv=False)[-1] == pytest.approx(6.5)
    rng = np.random.default_rng(94730436)
    for trial in (np.eye(2*a.m)[0], rng.normal(size=2*a.m),
                  rng.normal(size=2*a.m), rng.normal(size=2*a.m)):
        c = trial/np.linalg.norm(trial)
        density, _, _, rho, j = a.sources(c)
        assert np.max(np.sqrt(y)*abs(j)-density-density[::-1]) < 1.e-10
        assert w@abs(rho) <= 2.+1.e-10
        v, p, _, _ = a.fields(c)
        assert max(abs(v)) < pins["scalar_ceiling"]
        assert max(np.sqrt(y*p*p+(1-y)*p[::-1]**2)) < pins["magnetic_ceiling"]
        V = a.matter(v, p*0)-a.free
        D = a.matter(v*0, p)-a.mu*M
        np.testing.assert_allclose(D@M+M@D, 0., atol=1.e-14)
        np.testing.assert_allclose(V@M-M@V, 0., atol=1.e-14)
        assert c@V@c == pytest.approx(w@(rho*v)/2, abs=1.e-13)
        assert c@(free-D)@c == pytest.approx(w@(y*j*p), abs=1.e-13)
        assert np.linalg.norm(D@c)**2-np.linalg.norm(V@c)**2 > 6.48**2


def test_phase_area_ordering_on_equal_weight_cells():
    # Rank by sublevel area, independently in each occupation. Use a free linked
    # pair as a check of the ordering argument, including nonzero radial speeds.
    R, P = np.meshgrid(np.linspace(.1, 2., 150), np.linspace(-4., 4., 121))
    parent = np.hypot(P, R**2)+R**3+.2/R
    m, M = .025, .75
    empty = np.sort(parent.ravel())

    def excess(x):
        return np.sort((parent+2*np.hypot(x, 6.5/R)).ravel())-empty

    light, heavy = excess(m), excess(M)
    assert min(light) > 2*m
    assert max(heavy-light) < 2*(M-m)
    assert max(heavy/light) < bound.ratio_bound(m/M, 2*M) < M/m


def test_hindsight_only_and_sharp_necessary_slopes():
    electron = data("electron")
    muon = data("operation_muon_family_pauli_20261215")
    result = bound.audit(electron, muon)
    before = deepcopy(result)
    c = before.pop("comparison")
    assert 1 < result["mu_e_ceiling_if_mu_R_at_most_two_on_e_sublevel"] < 1.049
    assert 202 < result["general_mu_e_ceiling"] < 203
    required = c["required_mean_slope_over_two_if_floor_holds"]
    assert required > 1.0233
    assert c["max_e_excess_over_twice_mass_if_slope_holds"] == pytest.approx(
        1/required, abs=1.e-9)
    a, b = (Q(muon["family"][key]) for key in ("e_tau", "mu_tau"))
    e, m = (Q(muon["post_comparison"][key]) for key in ("e_tau", "mu_tau"))
    common = 2*(1-b)/(1-m)
    assert common*(1-m) == 2*(1-b)
    assert float(common*e/(2*a)) == pytest.approx(
        c["max_e_excess_over_twice_mass_with_tau"], abs=1.e-9)
    assert not any(result[k] for k in ("physical_prediction", "matching_sector_derived",
                                       "physical_mass_derived", "continuum_limit_proved"))
    muon["post_comparison"]["e_tau"] = "0.00028"
    moved = bound.audit(electron, muon)
    assert moved.pop("comparison") != c
    assert moved == before
    muon["measured_lepton_mass_input_to_projection"] = True
    with pytest.raises(ValueError):
        bound.audit(electron, muon)
