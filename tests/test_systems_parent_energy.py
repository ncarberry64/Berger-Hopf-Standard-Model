"""Independent radial, field, moving work and mass checks at the new checkpoint."""
import json
from math import hypot, log, pi

import numpy as np
import pytest

from bhsm.systems import (parent_energy_correction as correction, parent_energy_cycle as cycle,
                          parent_energy_motion as motion, parent_energy_stability as stability,
                          parent_energy_supply as supply)
from bhsm.systems.lepton_pressure import K, mode
from scripts import bhsm_parent_energy as driver

D = 1/(64*pi*pi)


def data(name):
    return json.loads((driver.ROOT/"artifacts"/"systems"/(name+".json")).read_bytes())


def test_unoccupied_parent_and_massless_pair_are_distinct():
    for renewed in (False, True):
        r = cycle.empty_radius(renewed)
        c = r if renewed else 1.
        v, force, empty = cycle.shell(r, 0., c, None, D)
        assert v == 0 and abs(force) < 1.e-9
        _, pressure, massless = cycle.shell(r, 0., c, 0., D)
        assert (massless-empty)*r == pytest.approx(2*K-D)
        assert pressure*r*r == pytest.approx(2*K-D)


@pytest.mark.parametrize("mass", [None, 0., .06, 1.])
def test_wall_is_hamiltonian(mass):
    r, p, c, h = .41, .34, .7, 1.e-5
    def energy(r, p):
        matter = 0. if mass is None else mode(mass*r, D)["energy"]
        rest = cycle.AREA*r**2
        return hypot(rest, p)+rest*r/3+(c+matter)/r
    v, f, actual = cycle.shell(r, p, c, mass, D)
    assert actual == pytest.approx(energy(r, p))
    assert (energy(r, p+h)-energy(r, p-h))/(2*h) == pytest.approx(v, abs=1.e-8)
    assert (energy(r-h, p)-energy(r+h, p))/(2*h) == pytest.approx(f, abs=1.e-7)


def test_cycle_derivatives_at_fixed_phase_area():
    m = .5
    step, target = 1.e-5, .125
    def at(m, action=target):
        return cycle.at_action(action, m, D, .5, order=64)
    row = at(m)
    d_mass = (at(m+step)["energy"]-at(m-step)["energy"])/(2*step)
    d_action = (at(m, target+step)["energy"]-at(m, target-step)["energy"])/(2*step)
    assert d_mass == pytest.approx(row["mass_derivative"], abs=5.e-8)
    assert d_action == pytest.approx(2*pi/row["period"], abs=5.e-8)
    assert cycle.check_motion(row, m, D) < 1.


def test_closed_storage_at_nonzero_momentum_and_either_exchange_direction():
    for r, c in ((.23, .19), (.39, .79), (.5, .5)):
        dc, out = supply.supply_rates(r, c, .7)
        assert out >= 0
        assert abs(dc/r-dc/c+out) < 1.e-12
    with pytest.raises(ValueError):
        supply.supply_rates(.5, 0., .3)
    init = (.51, .06, .46)
    row = supply.evolve(.06, D, init, 2., rate=.7, tol=1.e-11)
    assert row["error"] < 1.e-8 and row["outgoing"][-1] > 0


def test_dynamic_work_without_positive_level_reset():
    r, p, mass = .49, -.28, .61
    state = motion.launch(r, p, mass, D)
    state[2] = .36
    state[3:6] = np.array([2., 3., -6.])/7
    state[6:8] = .001, -.002
    rates = np.array(motion.rhs(0., state, mass, D))
    assert abs(rates[3:6]@state[3:6]) < 1.e-12

    def total(y):
        q, j, c, x, _, z, a, v, lost = y[:9]
        pair = 2*(mass*x+(K+a)*z/q)+(a*a+v*v/4)/(D*q)
        return hypot(cycle.AREA*q*q, j)+cycle.AREA*q**3/3+c/q-log(c)+pair+lost
    eps = 1.e-6
    assert abs(total(state+eps*rates)-total(state-eps*rates)) < 1.e-12
    assert rates[8] > 0


@pytest.mark.parametrize("family", ["e", "mu", "tau"])
def test_stability_is_the_tangent_of_the_same_moving_release(family):
    row = data("lepton_environment")["results"]["pressure"]["renewed"]["rows"][family]
    r, mass = row["r"], row["mass_parameter"]
    start = motion.launch(r, 0., mass, D)
    tangent = np.array([start[5], 0., -start[3]])
    rest = cycle.AREA*r*r
    def projected(delta):
        state = start.copy()
        state[:3] += delta[:3]*np.array([r, rest, r])
        state[3:6] += tangent*delta[3]+np.array([0., delta[4], 0.])
        state[6:8] += delta[5:]
        v = np.array(motion.rhs(0., state, mass, D))
        return np.array([v[0], r*v[1]/rest, v[2], r*tangent@v[3:6], r*v[4], r*v[6], r*v[7]])
    step = 1.e-6
    direct = np.column_stack([(projected(step*i)-projected(-step*i))/(2*step)
                              for i in np.eye(7)])
    op, h = stability.matrices(r, mass, D)
    np.testing.assert_allclose(op, direct, atol=5.e-9, rtol=1.e-9)
    assert sum(np.linalg.eigvalsh(h) < 0) == 2
    for speed in (.5, 1., 2.):
        fit = stability.growth(r, mass, D, speed)
        assert fit["positive_real_part"] > 0 > row["largest_real_part"]


def test_any_common_signed_dressing_misses_one_target():
    muon = data("operation_muon_family_pauli_20261215")
    expected = correction.requirements(muon["family"], muon["post_comparison"])
    assert 62.94 < expected["required_mu_over_e_reduction"] < 62.95
    assert expected["common_signed_minimax_floor"] > .01
    states = data("parent_energy")["results"]
    tree = np.array([float(muon["family"][k]) for k in ("e_tau", "mu_tau")])
    target = np.array([float(muon["post_comparison"][k]) for k in ("e_tau", "mu_tau")])
    for entry in states["correction"]["before_comparison"].values():
        direction = np.array([entry["e_shape"], entry["mu_shape"]])
        assert direction[0] >= direction[1] > 0
        # Best signed coefficient equates the two opposite relative errors.
        coeff = sum((target-tree)/target)/sum(direction/target)
        errors = (tree+coeff*direction)/target-1
        assert abs(errors[0]+errors[1]) < 1.e-12
        assert max(abs(errors)) >= expected["common_signed_minimax_floor"]-1.e-10


def test_trace_and_scope_and_locked_inputs(tmp_path):
    archive = data("parent_energy")
    assert archive["checkpoint"].startswith("94730436")
    assert not any(archive[k] for k in ("physical_prediction", "physical_masses_derived",
                   "actual_parent_reference_selected", "formal_promotion", "FULL_BHSM_COMPLETE"))
    for row in archive["results"].values():
        assert row["physical_prediction"] is False
    trial = archive["results"]["motion"]
    assert 197 < trial["cases"]["tau"]["zero_matter_energy_time"] < 198
    assert trial["cases"]["e"]["zero_matter_energy_time"] is None
    assert trial["cases"]["mu"]["zero_matter_energy_time"] is None
    assert trial["sampled_ratio_range"][0] < 1 < trial["sampled_ratio_range"][1]
    for row in trial["cases"].values():
        assert abs(row["last_sample_excess"]+row["extra_outgoing"]-row["initial_excess"]) < 5.e-7
    fake = tmp_path/"artifacts"/"systems"/"electron.json"
    fake.parent.mkdir(parents=True)
    fake.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        driver.audit(tmp_path)
