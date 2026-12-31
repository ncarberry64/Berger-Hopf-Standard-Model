"""Check the two scale equations and the coupled histories independently."""
from dataclasses import replace
import json
from math import exp, pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import parent_dynamics as motion
from bhsm.systems import parent_mean as mean
from bhsm.systems import parent_timing as timing
from bhsm.systems.passage_modes import Path as ChargedPath

BASE = Path(__file__).resolve().parents[1]/"artifacts"
RECORD = json.loads((BASE/"BHSM_aether_post_cut_self_similar_persistence_v15_47.json").read_bytes())
WEAK = json.loads((BASE/"systems/weak.json").read_bytes())
SAVED = json.loads((BASE/"systems/passage.json").read_bytes())["results"]["cycle"]["runs"]
JOIN = mean.Join.saved(RECORD)


def test_signed_rational_tangent_and_archived_mean():
    result = mean.turning_test(RECORD)
    y = RECORD["self_similar_reduction"]
    assert result["turn_with_nonnegative_added_energy"] is False
    assert JOIN.mean(1)[0] == pytest.approx(y["initial_G"], abs=1.e-14)
    g, derivative = JOIN.mean(y["minimum_radius"]/y["initial_radius"])
    assert abs(g-y["minimum_G"]) < 2.e-7 and abs(derivative) < 1.e-5
    modified = dict(RECORD, self_similar_reduction=dict(y, initial_G=.001))
    with pytest.raises(ValueError, match="archived"):
        mean.turning_test(modified)


@pytest.mark.parametrize("law", [JOIN, replace(JOIN, source_weight=(2*pi*pi)**2), mean.Round(1.)])
def test_derivative_of_constraint(law):
    # Choose a stress independent of the conserved energy at the test slice.
    for r in (1., 1.08, 2., 40.):
        def target(z):
            return law.rates(r*exp(z), 3.1-.14*z, .14)[0]
        dz = 1.e-5
        rate = law.rates(r, 3.1, .14)[1]
        assert rate == pytest.approx((target(dz)-target(-dz))/(4*dz), rel=2.e-8, abs=1.e-9)
        if isinstance(law, mean.Join):
            de, dp = law.static_deficit(r, 3.1, .14)
            assert de < 0
            assert np.max(abs(np.array(law.rates(r, 3.1+de, .14+dp)))) < 2.e-12


@pytest.mark.parametrize("family,unit", [("tau", 1.), ("mu", .1)])
def test_tabulated_transport_vs_direct(family, unit):
    p = ChargedPath.saved(WEAK, family, unit)
    end = 3.2 if family == "tau" else 51.
    grid = motion.table(p, end, 80)
    for z in np.linspace(0, np.log(end), 15):
        for delta in (-1.e-9, 1.e-9):
            block, tr, force = motion.direct(p, z, delta)
            h, g, p1, f1 = motion.operators(grid, z, delta)
            for x, y in ((h, block.h), (g, block.frame), (p1, tr), (f1, force)):
                assert np.max(abs(x-y)) < 1.e-7


def test_loaded_return_vs_direct_nonlinear_equations():
    # Direct Hamiltonian and canonical scalar momentum instead of the speed.
    row = SAVED["tau_1"]["pause_path_after_turn"]["inward_field"]
    path = ChargedPath.saved(WEAK, "tau", 1.)
    law = replace(JOIN, initial=1.)
    c = np.array(row["amplitudes"], float)@np.array([1., 1j])
    radius = float(row["vR"])/path.initial
    m = motion.History(path, law, radius)
    y = m.launch(radius, -1, c)
    sol = m.evolve(y, 1.)
    mass, k = 2*pi*pi*path.initial**2, path.initial**2/8

    def direct_rhs(t, state):
        z, u, delta, momentum = state[:4]
        s, r = 1+delta, exp(z)
        a = state[4:].view(complex)
        b, p, f = motion.direct(path, z, delta)
        kin = .5*momentum**2/(mass*r**3)
        pot = .25*mass*r**3*k*(delta*(2+delta))**2
        energy = 2*np.vdot(a, b.h@a).real/r+kin+pot
        trace = 2*np.vdot(a, p@a).real+3*(kin-pot)
        force = 2*np.vdot(a, f@a).real
        ds = momentum/(mass*r*r)
        dp = r*(force/s-mass*r**3*k*s*delta*(2+delta))
        da = -1j*b.generator(u-.5*ds/s)@a
        return np.r_[u, law.rates(r, energy, trace)[1], ds, dp, da.view(float)]

    # The independent endpoint deliberately keeps the full common phase.
    other = solve_ivp(direct_rhs, (0., sol.t[-1]), np.r_[y[:2], 0., 0., c.view(float)],
                      atol=2.e-13, rtol=1.e-9, method="DOP853")
    assert other.success
    final = sol.y[:, -1]
    alt = other.y[:, -1]
    a = np.ascontiguousarray(final[motion.STATE:]).view(complex)
    b = np.ascontiguousarray(alt[4:]).view(complex)
    assert abs(abs(np.vdot(a, b))-1) < 1.e-8
    assert np.max(abs(alt[:2]-final[:2])) < 1.e-8
    assert abs(alt[2]-final[3]) < 1.e-13
    assert abs(alt[3]/(mass*exp(3*alt[0]))-final[4]) < 1.e-11
    assert .498 < abs(a[0])**2 < .499
    assert final[7] > 1.85 and 0 < final[9] < .0002


def test_closed_return_uses_acceleration_through_zero_speed():
    path = ChargedPath.saved(WEAK, "tau", 1.)
    m = motion.History(path, mean.Round(1.), 3.4)
    sol = m.evolve(m.launch(), 1.)
    turn = sol.y_events[1][0]
    assert abs(turn[1]) < 1.e-12 and m.rhs(0., turn)[1] < -.5
    assert sol.y[1, -1] < 0 < sol.y[1, 0]
    assert timing.check(m, sol)["max_work_error"] < 1.e-9
    with pytest.raises(ValueError, match="real scale velocity"):
        motion.History(path, mean.Round(.01), 2.).launch()
