"""Independent checks of the motion ledger, returning states and sensitivity controls."""
import json

import numpy as np
import pytest

from bhsm.systems import motion_live, motion_path, motion_return
from bhsm.systems.exchange_price import complex_array
from scripts import bhsm_moving_levels as driver


@pytest.fixture(scope="module")
def data():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())["results"]


@pytest.fixture(scope="module")
def record():
    return driver.load_history()


@pytest.fixture(scope="module")
def levels():
    return motion_live.Levels(driver.saved.load(driver.ROOT, driver.saved.ELECTRON))


def test_signed_accounting(levels, record, data):
    w = np.array([abs(complex_array(r["amplitudes"]))**2 for r in record["periods"]])
    ends = np.array(data["path"]["endpoints"])[1:]
    assert np.max(abs(w@levels.e*2-ends[:, 7])) < 1.e-7
    assert np.all(ends[:, 4] >= ends[:, 5])
    assert np.all(ends[:, 5] >= ends[:, 6])
    assert ends[-1, 6] > .625
    assert abs(ends[-1, 0]-ends[0, 0]) < .0001
    assert ends[-1, 1] < ends[0, 1] and ends[-1, 2] > ends[0, 2]
    assert data["path"]["sign_defect"] < 1.e-7


def test_both_mass_blocks_in_lower_bound(levels):
    # +7.5 is only one energy unit above +6.5. Neglecting its correction fails here.
    samples = np.eye(len(levels.e))
    trial = motion_path.protection(levels.e, samples, 2*levels.e)
    assert trial[levels.e == 7.5, 5].item() == 0.
    assert trial[levels.first, 5] == 1.
    assert np.all(trial[:, 4] >= trial[:, 5])


def test_motion_and_means(record, data):
    rows = record["periods"]
    assert [r["turn"] for r in rows] == list(range(433, 865))
    result = data["path"]["through"]
    assert result["ground_estimate"] > .716 and result["speed_min"] > 6.
    assert result["summary"]["checks"]["angular"] < 1.e-12
    assert result["summary"]["relative_mean_residual"] < .00003
    assert abs(result["field_norm"]-data["field"]["measured_norm"]) < 1.e-10
    assert 0 < data["field"]["signal_estimate"] < data["field"]["observed_signal"]
    assert data["path"]["charge"]["contrast"]["minimum_estimate"] > .5
    assert not data["path"]["inferred_limit"]


def test_interference_and_loss(data):
    path = data["path"]
    costs = np.array(path["costs"])
    assert np.max(abs(costs[:, 0]-costs[:, 1:].sum(axis=1))) < 1.e-10
    a, b, c = path["blocks"]
    assert a["cost"][1] > b["cost"][1] > c["cost"][1]
    assert c["cost"][2] > b["cost"][2] and c["cost"][4] < 0
    assert 0 < c["losses"][1] < .27*a["losses"][1]
    assert path["last36"]["losses"][1] > c["losses"][1]


def test_relative_motion(levels, record, data):
    first = complex_array(record["initial_amplitudes"])
    last = complex_array(record["periods"][-1]["amplitudes"])
    def z(c):
        return 2*c[levels.first].conj()*c[levels.partners]
    result = data["path"]["through"]["phase"]
    log = np.array(result["log_amplitude"])+1j*np.array(result["angle"])
    assert max(abs(np.exp(log)-z(last)/z(first))) < 2.e-7
    assert result["cumulative_error"] < 1.e-6
    assert max(abs(np.sum(list(result["phase_terms"].values()), axis=0)-log.imag)) < 1.e-6
    assert data["path"]["through"]["high"][1]["window_product_size"] > .42


@pytest.mark.parametrize("frequency", ["16", "20", "22"])
def test_reconstruction(data, frequency):
    checks = data["flight"]["branches"][frequency]["checks"]
    solved = data["resonance"]["candidates"][frequency]
    assert abs(checks[-1]["energy"]-solved["live"]) < 2.e-7
    assert checks[-1]["min_contrast"] > .1
    assert checks[-1]["column_error"] < 1.e-10
    assert checks[-1]["trace_error"] < 2.e-9
    assert checks[-1]["contact"]+checks[-1]["shear"] < 1.e-16
    if frequency == "16":
        assert checks[-1]["max_state_error"] < checks[0]["max_state_error"]/1000


def test_equal_energy_not_an_attractor(data):
    a, b, c = data["flight"]["equal_energy"]
    for row in (a, b, c):
        assert abs(row["cost_change"]) < 1.e-12
        assert row["contact"] > 1.e4*row["work_error"]
        assert row["angular"] < 1.e-11
    assert abs(a["contact"]/b["contact"]-4) < 1.e-4
    assert abs(c["contact"]/b["contact"]-1) < 1.e-4


def test_reconstructed_corner(levels, data):
    coeff = data["resonance"]["candidates"]["16"]["coefficients"]
    fit = motion_return.Fit(levels, n=16, K=coeff["k"])
    sol = ([(coeff["nu"]-6.5)*1000], np.array(coeff["column"]),
           np.array(coeff["potential"]), np.array(coeff["speed"]))
    saved, freq, energy = motion_return.prepare(levels, fit, sol, 384)
    assert energy > 0 and abs(freq-coeff["nu"]) < 1.e-12
    left, memory = motion_path.endpoint(levels.layer, saved, discrepancy=True)
    assert max(abs(memory)) < 1.e-7 and max(abs(left)) < 1.e-7
    for amplitude in [-1.e-4, 1.e-4]:
        _, result = motion_return.tilt(levels, saved, amplitude)
        assert result["initial_rate"] > 0
        assert abs(result["cost_change"]) < 1.e-12


def test_inherited_defect(data):
    sensitivity = data["path"]["sensitivity"]
    a, b, c = sensitivity["propagation"]
    assert a["fresh_memory"] > b["fresh_memory"] > c["fresh_memory"]
    assert abs(c["increment"]-sensitivity["predicted_increment"]) < 1.e-10
    assert c["fresh_moment"] < 1.e-11
    assert .01 < sensitivity["mixing_difference"]/sensitivity["control_loss"] < .02
