"""Independent tests of dynamic charge, reaction and electric orientation after release."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import selection_radial as sr


@pytest.fixture(scope="module")
def problem():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    a = sr.Linked(json.loads(path.read_bytes()), 5)
    return sr.Radial(a, sr.stream_response(a, a.lam/3))


@pytest.fixture(scope="module")
def history(problem):
    return sr.sample(problem, 1/32)


def test_dynamic_current_and_scalar_projection(problem):
    a = problem.a
    c = (problem.c+.3j*problem.excited)/np.sqrt(1.09)
    u, d = a.spin(c)
    u, d = a.u@u, a.d@d
    f = (abs(u)**2+abs(d)**2).sum(axis=1)
    j3 = (abs(u)**2-abs(d)**2)@[1., -1.]
    cross = 2*(u.conj()*d).real@[1., -1.]/np.sqrt(a.y*(1-a.y))
    j = j3-(1-a.y)*cross+(j3+a.y*cross)[::-1]
    voltage, source = problem.sources(c.real, c.imag)
    rho = a.v[:, problem.scalar].T@(a.w*(f-f[::-1]))
    np.testing.assert_allclose(voltage*problem.gauss, a.lam*rho, atol=2.e-12)
    np.testing.assert_allclose(source, a.p.T@(a.w*a.y*j), atol=2.e-12)


def test_energy_gradient_and_wave_equation(problem):
    a = problem.a
    z = problem.initial(1/32)
    z[problem.size:2*problem.size] += .009*problem.excited
    z[-1] = 1.e-6
    def energy(state):
        x, y, p, w = problem.unpack(state)
        v, _ = problem.sources(x, y)
        h = problem.operator(v/2, p)
        return 2*(x@h@x+y@h@y)+(w@w+(p*problem.omega2)@p)/a.lam
    vel = problem.rate(0., z)
    step = 2.e-5
    assert abs(energy(z+step*vel)-energy(z-step*vel)) < 1.e-12
    perturb = np.zeros_like(z)
    perturb[2*problem.size+1] = 1.
    grad = (energy(z+step*perturb)-energy(z-step*perturb))/(2*step)
    assert abs(grad+2*problem.unpack(vel)[3][1]/a.lam) < 1.e-9


def test_frozen_control_and_reversibility(problem):
    a = problem.a
    t = np.linspace(0., 2*np.pi, 17)
    c = problem.control(1/32, t)
    assert np.max(abs(np.linalg.norm(c, axis=0)-1)) < 1.e-12
    assert np.ptp(sr.distance(c, problem.c)) < 1.e-12
    assert abs(1-2*problem.c@problem.mass@problem.c-a.contrast(problem.c)) < 1.e-12
    z = problem.initial(1/32)
    z += .01*problem.rate(0., z)
    def conjugate(v):
        x, y, p, w = problem.unpack(v)
        return np.r_[x, -y, p, -w]
    np.testing.assert_allclose(problem.rate(0., conjugate(z)), -conjugate(problem.rate(0., z)),
                               atol=1.e-12)


def test_radial_flow_and_energy_exchange(history):
    d = history
    assert np.max(abs(d["angular"]-5)) < 1.e-11
    assert np.ptp(d["field_angular"]) > 7.e-5
    assert np.max(abs(d["continuity"])) < 1.e-10
    assert np.ptp(d["energy"]) < 1.e-10
    integrated = np.trapezoid(d["power"], d["time"])
    assert abs(integrated-d["magnetic"][-1]-d["transverse"][-1]+d["magnetic"][0]) < 1.e-10
    assert d["transverse"][0] == 0 and d["transverse"].max() > 1.e-6


def test_near_return_is_to_disturbed_launch(history):
    assert history["launch_defect"][-1] < 1.e-5
    assert history["launch_defect"][-1] > history["frozen_defect"][-1]
    assert history["distance"].min() > .0312
    assert history["difference"].max() < 4.e-6
    assert history["charge"].min() > .962
    assert history["dipole"].min() < .70 < history["dipole"].max()


@pytest.mark.parametrize("index,sign,turns", [(128, 1, 2.5), (184, -1, -1.5)])
def test_angular_direction_and_turn_count(problem, history, index, sign, turns):
    a = problem.a
    y = np.linspace(0., 1., 257)
    e, de = sr.basis(y, 1, 0, a.field_order)
    v = -e@history["velocity"][:, index]
    dv = -de@history["velocity"][:, index]
    f, df = y*v, v+y*dv
    assert (sign*2*(f[::-1]*df+df[::-1]*f)).min() > 0
    angle = np.unwrap(np.angle(f[::-1]+1j*f))
    assert abs((angle[-1]-angle[0])/np.pi-turns) < 1.e-10
    assert sr.sign_profile(history, index, sign)["direction_change_over_pi"] == turns
