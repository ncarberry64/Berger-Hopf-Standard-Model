"""Check the growing sidebands without re-solving any base orbit."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import cycle_drag
from bhsm.systems import equilibrium_stability as stability
from bhsm.systems.recirc_loop import T

ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


@pytest.fixture(scope="module")
def saved():
    return tuple(json.loads((ROOT/(s+".json")).read_bytes()) for s in ("electron", "moving_levels"))


@pytest.fixture(scope="module")
def q(saved):
    electron, results = saved
    coeff = results["results"]["resonance"]["candidates"]["16"]["coefficients"]
    return stability.Variations(electron, coeff, count=65)


@pytest.mark.parametrize("i", [0, 7, 23])
def test_coupled_derivative(q, i):
    """Simultaneously vary charge, Maxwell, both shifts as a difference, and strain."""
    x, s, d = q.states[i], q.sigma[i], q.d[i]
    layer = q.l.layer
    random = np.random.default_rng(80+i)
    dx, ds, dd = [random.normal(size=len(a)) for a in (x, s, d)]

    def rhs(t):
        u, v, w = x+t*dx/q.scale, s+t*ds, d+t*dd
        source = layer.sources(u)
        load, extra = q.fit.s.evaluate(u, w)
        return np.r_[q.scale*(layer.rate(u, source, v, q.nu)+extra), source[2], load]

    a, b, c = q.matrices(x, layer.sources(x), s, d)
    reference = np.r_[a@dx+b@np.r_[ds, dd], c@dx]
    # Centered difference extrapolates the cubic contribution exactly.
    t = 1.e-4
    estimate = (8*(rhs(t)-rhs(-t))-(rhs(2*t)-rhs(-2*t)))/(12*t)
    assert np.max(abs(reference-estimate)) < 1.e-8


def test_recover_high_frequencies(q):
    layer = q.l.layer
    for j in [1, 2]:
        full = stability.response(layer, q.w, 1j*q.n*j)
        assert np.linalg.norm(full[:7, :7]-q.fit.shift[j]) < 1.e-15
        assert np.linalg.norm(full[7:, 7:]-np.diag(q.fit.deform[j])) < 1.e-15


def test_near_contact_resonance(q):
    """Both angular fields respond, but only the reflected one contributes work."""
    layer = q.l.layer
    for n in (2, 4):
        cost = cycle_drag.transfer(layer, n=n)["cost"]
        drive = stability.response(layer, q.w, 1.e-6+1j*n)[:7, :7]
        power = -1j*n*T*(drive-drive.conj().T)
        assert np.linalg.norm(cost-power) < 2.e-7


def test_transverse_growth(saved):
    data = stability.audit(*saved)
    assert not data["nonlinear_instability_proved"]
    assert not data["all_modes_scanned"]
    for i, entry in enumerate(data["branches"]):
        trace = entry["convergence"]
        assert entry["mode"]["dominant_level"] == [-11.5, -15.5, -17.5][i]
        assert entry["mode"]["charge_contrast"] > .14
        assert entry["mode"]["norm_error"] < 1.e-11
        assert entry["mode"]["residual"] < 1.e-10
        assert entry["forward"]["state_error"] < 1.e-8
        assert entry["forward"]["inventory_error"] < 1.e-12
        assert entry["forward"]["trace_error"] < 1.e-8
        assert abs(trace[0]["sigma"]-trace[-1]["sigma"]) < 1.e-7
        assert 1.002 < entry["per_trip"] < 1.005
        assert abs(np.log(entry["per_trip"])*entry["e_fold_trips"]-1.) < 1.e-5
    control = data["branches"][0]["control"]
    assert control["transmitting_growth"] > data["branches"][0]["growth"]
    assert control["held_parent_local_max_real"] < 1.e-10
