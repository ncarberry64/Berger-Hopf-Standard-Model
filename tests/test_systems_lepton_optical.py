"""Optical state checks independent of the original moving Pauli comparison."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import lepton_optical as optical


def data(name):
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return json.loads((root/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def inputs():
    return data("electron"), data("circulation"), data("operation_muon_family_pauli_20261215")


def test_scales_preserve_controls_and_use_only_the_tree(inputs):
    electron, _, muon = inputs
    cold = deepcopy(electron)
    trial = deepcopy(muon)
    trial["post_comparison"] = {"inputs_to_projection": False}
    trial["conditional_local"] = {}
    scales = optical.scales(electron, trial)
    assert scales["tau"] == pytest.approx(1.5, abs=1.e-11)
    assert scales["mu"]/scales["e"] == pytest.approx(float(muon["family"]["mu_e"]))
    optical.stationary(electron, scales["mu"])
    assert cold == electron
    trial["family"]["mu_tau"] = "0.05"
    with pytest.raises(ValueError, match="family weight"):
        optical.scales(electron, trial)


def test_free_identity_and_four_slopes(inputs):
    a, _, _, _ = optical.stationary(inputs[0], .8)
    a.lam = 0.
    c, level, _ = a.solve()
    r = optical.tangent(a, c, level)
    x, k = a.mu, a.n+1.5
    assert level == pytest.approx(np.hypot(x, k), abs=1.e-12)
    J = 2*a.w@(a.y*a.sources(c)[-1])
    S = 4*c[:a.m]@c[a.m:]
    assert abs(J**2+S**2-4) < 1.e-11
    slopes = [r[k] for k in ("dS_dx", "dS_db", "dJ_dx", "dJ_db")]
    expected = 2*np.array([k*k, k*x, -k*x, -x*x])/level**3
    np.testing.assert_allclose(slopes, expected, atol=1.e-12, rtol=0.)


def test_dilation_at_fixed_mass_and_external_probe(inputs):
    electron = inputs[0]
    x, h = .7, .0005
    r = optical.row(electron, x, 12)
    def scaled_energy(t):
        return np.exp(-t)*optical.stationary(electron, x*np.exp(t))[-1]["energy"]
    lo, hi = scaled_energy(-h), scaled_energy(h)
    assert abs((lo-hi)/(2*h)-r["pressure_work"]) < 1.e-6
    curvature = (lo+hi-2*r["energy"])/h**2
    assert abs(curvature-r["pressure_work"]+r["d_work_d_log_radius"]) < 3.e-6
    # Joint variation of mass and external potential checks the mixed signs.
    values = [optical.stationary(electron, x+t, probe=-2*t)[-1] for t in (-h, h)]
    for k, derivative in (("energy", r["scalar"]+2*r["current"]),
                          ("current", r["dJ_dx"]-2*r["dJ_db"]),
                          ("scalar", r["dS_dx"]-2*r["dS_db"])):
        assert abs((values[1][k]-values[0][k])/(2*h)-derivative) < 2.e-8


def test_interacting_ordering_and_scope(inputs):
    result = optical.audit(*inputs)
    e, m, t = (result["cases"][name] for name in ("e", "mu", "tau"))
    assert 1 < m["energy"]/e["energy"] < 1.001
    assert abs(e["contrast"]-m["contrast"]) < 1.e-8
    assert 40830 < m["dJ_db"]/e["dJ_db"] < 40850
    for r in (e, m, t):
        assert 0 < r["circle_slack"] < 5.e-8
        assert abs(r["dJ_dx"]+r["dS_db"]) < 1.e-10
        assert r["d_work_d_log_radius"] < 0
    assert result["indefinite_stationary_tangent"]
    assert not any(result[k] for k in ("physical_prediction", "physical_mass_derived",
                                       "pauli_moment_derived", "stability_derived"))
