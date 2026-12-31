"""Independent checks on the open Maxwell comparison."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import renewal_routes as rr


@pytest.fixture(scope="module")
def model():
    return rr.trace(.25, .625, .125)


def test_recovered_branch():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    support, spikes = [json.loads((folder/(key+".json")).read_bytes())
                       for key in ("angular_support", "spikes")]
    result = rr.audit(support, spikes)
    front, pulse = result["formation"], result["pulse"]
    assert front["left_angular_momentum"] == -front["right_angular_momentum"]
    assert front["split_angular_momentum"] == 0
    assert pulse["max_abs_relative_tip_change"][4] > .5
    assert pulse["max_abs_relative_tip_change"][-1] < .001
    assert pulse["one_side_incident"] == pytest.approx(20/7)
    assert not result["free_pressure_balance"] and not result["physical_prediction"]


def test_modal_trace_and_wall_arm(model):
    omega = .6*rr.K
    q = model.solve(omega)
    # Reconstruct the entire complex boundary equation with its outgoing mode.
    k = model.k
    b = model.incident
    residual = model.static@q - b - .5j*omega*(b@q)*b
    residual += model.modes.T@((np.sqrt(k*k-omega**2)-k)*(model.modes@q))
    assert np.linalg.norm(residual) < 1.e-11
    delta = (-1.)**np.arange(1, len(k)+1)-1
    assert delta@((model.modes@q)/k**2) == pytest.approx(model.first@q, abs=1.e-10)
    with pytest.raises(ValueError):
        model.solve(rr.K)


def test_front_in_time(model):
    # Independently integrate the empty-strip power deficit in a finite time box.
    omega, w = rr.band(120)
    limit = .75*rr.K
    x = 2*omega/limit
    h = np.where(x < 1, 1-1.5*x*x+.75*x**3, (2-x)**3/4)
    t, wt = roots_legendre(512)
    t *= 128
    wt *= 128
    phase = np.exp(-1j*np.outer(t, omega))
    np.testing.assert_allclose((phase@(w*h)).real/np.pi,
                               3*limit/(8*np.pi)*np.sinc(limit*t/(4*np.pi))**4,
                               atol=1.e-12)
    drive = (phase@(w*h*1j/omega)).real/np.pi+.5
    response = np.array([model.solve(z)@model.incident for z in omega])
    reflected = (phase@(w*h*response)).real/(2*np.pi)
    transmitted = drive-reflected
    deposited = 2*wt@(drive**2-reflected**2-transmitted**2)
    assert deposited == pytest.approx(rr.front(model)["deposited_energy"], abs=5.e-7)


@pytest.mark.parametrize("omega", [.8, 1.4])
def test_dynamic_tip_force_from_compliance(model, omega):
    # Differentiate the real, propagating-mode-subtracted trace response.
    def compliance(offset):
        trial = rr.trace(.25, .625, offset)
        jump = trial.incident@trial.solve(omega)
        return (jump/(1+.5j*omega*jump)).real
    dh = 1.e-5
    diff = (compliance(.125+dh)-compliance(.125-dh))/(2*dh)
    q = model.solve(omega)
    force = np.pi*np.array([-1., 1., -1., 1.])@abs(model.tips(q))**2
    assert force == pytest.approx(diff*abs(1+.5j*omega*(model.incident@q))**2, abs=2.e-8)


def test_two_incident_sides_and_passivity(model):
    for om in (.1, .5, 1., 1.4):
        for a, b in [(1., 0.), (.5, .5), (.5-1j, .5+1j)]:
            q = (a+b)*model.solve(om)
            reflected = -.5j*om*(model.incident@q)
            incoming = abs(a)**2+abs(b)**2
            left, right = abs(b-reflected)**2, abs(a-reflected)**2
            assert left+right == pytest.approx(incoming)
            pressure = 2*np.real(np.conj(a-b)*reflected)
            assert abs(a)**2-abs(b)**2+left-right == pytest.approx(pressure)


def test_mirror_fixed_routes(model):
    other = rr.trace(.25, .625, -.125)
    a, b = rr.packet(model), rr.packet(other)
    assert a["reflected"] == pytest.approx(b["reflected"])
    assert a["torque_impulse"] == pytest.approx(-b["torque_impulse"])
    assert a["transverse_impulse"] == pytest.approx(-b["transverse_impulse"])
