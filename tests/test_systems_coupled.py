"""Integration checks on the saved preparation, two neutral modes and shared geometry."""
import json
from fractions import Fraction as Q
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import coupled


@pytest.fixture(scope="module")
def inputs():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def load(name):
        return json.loads((root/f"{name}.json").read_bytes())

    return load("slice_path"), load("baseline")["results"]["family"]["kernel"], load("state_response")


@pytest.fixture(scope="module")
def run(inputs):
    return coupled.audit(*inputs)


def test_formation_uses_local_field_and_constrained_expansion(inputs):
    with mp.workdps(46):
        p = coupled.parameters(*inputs[:2])
        r, seed = p.radius, mp.mpf("0.01")
        assert mp.almosteq(p.masses[0]*r, mp.mpf("1.5"))
        state = coupled.initial(p, seed)
        assert state[0:2] == (r, r) and state[4:8] == (seed, seed, 0, 0)
        assert state[8:11] == (1, 0, 0)
        # At formation each pair is the positive-minus-negative spectral swap.
        momentum = (mp.mpf("1.5")+seed)/r
        levels = [mp.sqrt(m*m+momentum**2) for m in p.masses]
        for i, (mass, level) in enumerate(zip(p.masses, levels, strict=True)):
            assert state[12+3*i:15+3*i] == (mass/level, 0, momentum/level)
        charge = sum(momentum/e for e in levels)
        assert state[11] == -charge
        volume = 2*mp.pi**2*r**3
        magnetic = sum(p.kinetic)*volume*(2*seed/r**2)**2/2
        energy = 2*sum(levels)+charge**2/(2*volume*p.v0**2)+magnetic
        h = mp.sqrt(p.kappa*energy/(3*volume)-1/r**2)
        assert mp.almosteq(h, state[2]) and state[2] == state[3] > 0
        assert coupled.initial(p, seed, -1)[2:4] == (-state[2], -state[3])
        # The magnetic stress and the interaction both enter the initial shear.
        _, data = coupled.evaluate(state, p)
        diff = 2*seed*charge/r-2*magnetic
        assert abs(data["shear_acceleration"]-p.kappa*diff/volume) < mp.mpf("1e-40")


def test_saved_scope_and_new_trajectory(inputs, run):
    path, _, saved = inputs
    assert not run["physical_parent_dynamics"] and run["kinetic_weights_at_unit_multiplier"] == [6, 10]
    row = run["branches"]["empty"]
    with mp.workdps(40):
        span = mp.mpf(path["duration"])*(mp.mpf(path["u"][-2])-mp.mpf(path["u"][1]))
        assert abs(mp.mpf(run["duration"])/span-1) < mp.mpf("1e-17")
        assert abs(mp.log(mp.mpf(row["initial"]["A"]))-mp.mpf(path["log_radius"][1])) < mp.mpf("1e-17")
        # Only the starting radius and clock interval are shared with the saved run.
        old = saved["results"]["shared_background"]["branches"]["hidden"]
        current = mp.mpf(row["final"]["electric_current"])-mp.mpf(old["electric_current"][0])
        delta = mp.log(mp.mpf(row["final"]["mean_radius"]))-mp.mpf(path["log_radius"][-2])
        comparison = row["comparison"]
        assert delta > 0 and current > 0
        assert abs(current-mp.mpf(comparison["final_current_minus_saved_prescribed"])) < mp.mpf("1e-17")
        assert abs(delta-mp.mpf(comparison["final_mean_log_radius_minus_prescribed"])) < mp.mpf("1e-11")
        # Two integrations of the empty-field stress predict log(C/A) at fourth order.
        radius = mp.mpf(row["initial"]["A"])
        volume = 2*mp.pi**2*radius**3
        s = -mp.mpf(row["initial"]["electric_current"])/2
        leading = -8*s*s*span**4/(30*volume**2)
        assert abs(mp.mpf(row["final"]["log_shape"])/leading-1) < mp.mpf("0.001")


@pytest.mark.parametrize("name", ["magnetic", "empty", "double_kinetic"])
def test_feedback_work_transfer_and_reverse_error(run, name):
    row = run["branches"][name]
    start, end, work = ({k: Q(v) for k, v in row[key].items()}
                        for key in ("initial", "final", "integrals"))
    assert start["w_minus_b"] == start["E_Q"] == start["gradient"] == 0
    assert end["gradient"] > 0 and end["other_neutral"] > 0 and end["w_minus_b"] > 0
    assert end["fractional_mass_shift"] < 0 and end["shear_rate"] < 0
    assert work["Q_matter_to_electric"] > 0 and work["matter_to_electric"] > 0
    # Curl supplies electric energy with a seed. Without it the magnetic mode receives energy.
    curl_sign = -1 if name == "empty" else 1
    for prefix in ("", "Q_"):
        transfer = work[prefix+"magnetic_to_electric"]
        assert transfer*curl_sign > 0
        gain = work[prefix+"matter_to_electric"]+work[prefix+"electric_work"]
        assert abs(end[prefix+"electric"]-gain-transfer) < Q("1e-22")
    assert abs(end["magnetic"]-start["magnetic"]-work["magnetic_work"]
               +work["magnetic_to_electric"]) < Q("1e-17")
    assert start["fraction"] == Q(1, 4) and 0 < end["fraction"] < start["fraction"]
    assert run["field_poynting_normal"] == "0" and work["outward_sweep"] > 0
    assert abs(end["inside"]-start["inside"]-work["inside_work"]+work["outward_sweep"]) < Q("1e-16")
    assert Q(row["parent_final"]["proper_normal_speed"]) == 0 and -1 < end["cut_speed"] < 0
    errors = row["max_absolute_residuals"]
    assert {"gauss", "momentum", "einstein", "purity", "reverse", "split", "outside"} <= errors.keys()
    assert max(map(Q, errors.values())) < Q("1e-20")
    assert Q(row["step_doubling"]) < Q("1e-15")


def test_continuous_occupation_retains_a_phase_relative_to_the_scalar(run):
    branches = run["branches"]
    for row in branches.values():
        # A freshly aligned eigenspinor has a*y - d*x = 0 even in a rotated frame.
        before = list(map(Q, row["initial_state_35_digits"]))
        after = list(map(Q, row["final_state_35_digits"]))
        for i in (12, 15, 18):
            assert before[8]*before[i+1]-before[9]*before[i] == 0
            assert abs(after[8]*after[i+1]-after[9]*after[i]) > Q("1e-15")
        assert abs(-2*sum(after[14::3])-Q(row["final"]["electric_current"])) < Q("1e-17")
    # Varying the kinetic multiplier changes the initial energy at fixed matter data.
    magnetic, double = branches["magnetic"], branches["double_kinetic"]
    assert magnetic["initial_state_35_digits"][8:] == double["initial_state_35_digits"][8:]
    assert Q(double["initial"]["h"]) > Q(magnetic["initial"]["h"])
    assert Q(double["final"]["w_minus_b"]) < Q(magnetic["final"]["w_minus_b"])


def test_invalid_preparation_clock_and_domain(inputs):
    path, family, _ = inputs
    p = coupled.parameters(path, family)
    with pytest.raises(ValueError, match="scope"):
        coupled.audit(path, family, {"results": {"shared_background": {
            "order": family["inputs"]["order"], "physical_prediction": True}}})
    with pytest.raises(ValueError, match="positive"):
        coupled.parameters(path, family, gauge_scale=0)
    with pytest.raises(ValueError, match="interval"):
        coupled.parameters({**path, "duration": "0"}, family)
    with pytest.raises(ValueError, match="branch"):
        coupled.initial(p, sign=0)
    with pytest.raises(ValueError, match="step"):
        coupled.solve(p, True)
    with pytest.raises(ValueError, match="no real"):
        coupled.initial(coupled.parameters(path, family, kappa=1))
    with pytest.raises(ValueError, match="timelike"):
        coupled.solve(coupled.parameters(path, family, kappa=100), 1)
