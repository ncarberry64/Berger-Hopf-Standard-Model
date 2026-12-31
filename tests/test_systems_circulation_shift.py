"""Independent differential and integral checks of the transverse frame comparison."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import binding_contact, circulation_shift as shift


@pytest.fixture(scope="module")
def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    old, electron = [json.loads((folder/(key+".json")).read_bytes())
                     for key in ("binding", "electron")]
    return binding_contact.Tubes(electron), shift.audit(old, electron)


def point(y, angle):
    r = 2*np.sqrt(y*(1-y))
    return np.array([2*y-1, r*np.cos(angle), r*np.sin(angle)])


def turn(x, axis, time):
    # Exact integral curve of an invariant unit generator on the Hopf base.
    a, b = np.cos(2*time), np.sin(2*time)
    return a*x+b*np.cross(axis, x)+(1-a)*axis*(axis@x)


def values(x, time, tubes):
    state = shift.stream(x, time, tubes)
    b, d, w = state["magnetic"], state["electric"], state["shift"]
    g = state["return_density"]
    plus = state["child"]-w
    minus = state["compensator"]-g*w
    return np.array([b, d, d+np.cross(w, b), b-np.cross(w, d), plus, minus, np.full(3, g)])


def difference(func, h):
    return (-func(2*h)+8*func(h)-8*func(-h)+func(-2*h))/(12*h)


@pytest.mark.parametrize("time", [0., 1.2, np.pi, 5.7])
def test_maxwell_and_individual_continuities_in_both_tubes(inputs, time):
    t, _ = inputs
    b = t.boundary(time)[0]
    for y in (.004, (t.edge+b)/2, .31, .65, 1-(t.edge+b)/2, .994):
        x = point(y, 1.7+4*y)
        vals = values(x, time, t)
        dt = difference(lambda h: values(x, time+h, t), 2.e-5)
        spatial = np.array([difference(lambda h: values(turn(x, e, h), time, t), 3.e-6)
                            for e in np.eye(3)])
        def curl(i):
            return 2*vals[i]+np.cross(np.eye(3), spatial[:, i]).sum(axis=0)
        def div(i):
            return np.trace(spatial[:, i])
        assert abs(div(0)) < 1.e-9
        assert abs(div(1)-t.coupling*(1-vals[6, 0])) < 1.e-8
        np.testing.assert_allclose(curl(2)+dt[0], 0., atol=1.e-8)
        np.testing.assert_allclose(curl(3)-dt[1], t.coupling*(vals[4]-vals[5]), atol=1.e-8)
        assert abs(div(4)) < 2.e-6
        assert abs(div(5)+dt[6, 0]) < 2.e-6


def test_direct_angular_mean_stress_and_pressure_sign(inputs):
    t, data = inputs
    for y in (.012, .028, t.edge, .2, .5):
        q = t.current(y, 1.)[0]
        base, after = shift.normal_stress(y, q, t.coupling)
        samples = []
        for angle in np.arange(16)*np.pi/8:
            state = shift.stream(point(y, angle), 1., t)
            d, b, n = state["electric"], state["magnetic"], state["normal"]
            tensor = .5*(b@b+d@d)*np.eye(3)-np.outer(b, b)-np.outer(d, d)
            samples.append(n@tensor@n/t.coupling)
            assert abs(np.cross(d, b)@n) < 1.e-13
        assert abs(np.mean(samples)-after) < 2.e-11
        assert abs(after) < .00001*base
    assert -2.1e-6 < data["construction"]["face_pressure_ratio"] < -2.e-6


def test_energy_momentum_and_speed_bounds(inputs):
    t, data = inputs
    result = data["construction"]
    energy = momentum = 0.
    for y, w in zip(*t.points(1.4)):
        for angle in np.arange(8)*np.pi/4:
            state = shift.stream(point(y, angle), 1.4, t)
            d, b = state["electric"], state["magnetic"]
            energy += w*(d@d)/(16*t.coupling)
            momentum += w*np.cross(d, b)[0]/(8*t.coupling)
            assert np.linalg.norm(state["child"]) <= result["child_speed_ceiling"]
            g = state["return_density"]
            assert np.linalg.norm(state["compensator"]) <= g*result["return_speed_ceiling"]
    old = t.snapshot(1.4)["energy"]
    assert abs(energy-old-result["added_normal_electric_energy"]) < 1.e-7
    assert abs(momentum-result["electromagnetic_killing_momentum"]) < 1.e-7
    assert result["missing_countermomentum_with_cold_carriers"] > 2842


def test_projection_applies_to_both_signs_and_finite_intervals(inputs):
    t, data = inputs
    lam = t.coupling
    v = data["projection"]["shift_supremum_floor_arbitrary_density"]
    assert abs(9*v*v/lam+3*np.pi*v-(9/lam-3*(1+v))) < 1.e-6
    energy = data["projection"]["transverse_electric_energy_floor"]
    assert energy > .995*9/(2*lam)
    assert shift.projection(lam, displacement=6.)[1] == 0.
    assert shift.projection(lam, speed=.5)[1] > 4*energy
    assert data["separate_clock_collar_expansion_derivative_ceiling"] < -812.
