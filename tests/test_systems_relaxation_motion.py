"""Independent checks on inverse pressure, projected forces and forward trajectories."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, renewal_profile as pr
from bhsm.systems import localization_field as lf, relaxation_pressure as p
from bhsm.systems import relaxation_material as rm, relaxation_motion as em


def saved(key):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")).read_bytes())


@pytest.fixture(scope="module")
def flow():
    old, r, *_ = ar.inputs(*map(saved, ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = pr.form(old, r, n=40, order=288, shapes=28)
    return em.Response(rm.Chart(rm.Material(sol, 4)), 4, 128, support="unloaded", frame=5)


def test_label_at_reference(flow):
    model = flow.chart.model
    lam, P, _, _, slope = model.material(0.)
    assert np.max(abs(lam/flow.sol.material.lam-1)) < 1.e-7
    assert np.max(abs(P-flow.sol.material.P)) < 1.e-9
    assert np.max(slope) < -.37
    t = lf.green(flow.sol, 8, levels=12)
    assert np.max(abs(t[model.pairs]-model.zero[18:])) < 1.e-13


@pytest.mark.parametrize("point", [(-.22, .032), (-.007, -.001), (.042, -.053)])
def test_dynamic_coefficients(flow, point):
    a = flow.chart.at(point)
    b = flow.chart.model.tangent(*point)
    assert np.max(abs(a[0]-b[0])) < 2.e-8
    assert np.max(abs(a[1:]-b[1:])) < 2.e-5
    assert abs(flow.sol.dx@flow.chart.model.material(point[0])[1]-1.) < 1.e-8


def test_pressure_mean(flow):
    model = flow.chart.model
    assert 570 < p.mean(model, 0.) < 571
    assert p.mean(model, -.01) < -200
    # Median flux subtraction is sensitive to the profile near cos(2f)=0.
    # The local slope is about 79811 per unit width. Check the location
    # separately from the actual residual, resolving seven decimal places.
    center = saved("relaxation")["results"]["pressure"]["balanced_width"]
    assert p.mean(model, center-5.e-8) < 0 < p.mean(model, center+5.e-8)


def test_affine_carrier(flow):
    prof = p.Profile(flow.chart.model, -.007, 4)
    a = np.array([.005, -.001, .0003, .0001])
    plus, minus = prof.deform(a), prof.deform(-a)
    assert np.max(abs((plus[0]+minus[0])/2-prof.lam)) < 2.e-15
    for result in [plus, minus]:
        assert abs(flow.sol.dx@result[1]-1) < 1.e-8
        assert max(result[-1]) < 0.


def test_reconstructed_pressure_and_unused_mode(flow):
    w, b, pressure, g, H, _, err = p.balance(flow, count=4)
    model = flow.chart.model
    center = saved("relaxation")["results"]["pressure"]["balanced_width"]
    assert abs(w-center) < 5.e-8
    assert abs(p.mean(model, w)) < .001
    # Independent median-fit intervals from the original pressure audit.
    assert max(abs(p.mean(model, w, span)) for span in (.035, .055)) < .1
    assert err < 1.e-7 and np.linalg.eigvalsh(H)[0] > 400
    env = p.Environment(flow.chart.model, pressure, w)
    assert abs(env.force(w)-g[-1]) < 1.e-5
    flow.bath = env
    try:
        state = flow.initial("apart", (w, b))
        rate = flow.rhs(state)[1]
        assert max(abs(rate[:4])) < 1.e-5
        assert max(abs(rate[4:])) > 1.e-4
        a = flow.initial("apart", (w+.0001, b))
        assert flow.rhs(a)[1][2] < -3
    finally:
        flow.bath = None


def test_rotating_energy_derivatives(flow):
    state, m, q, v = flow.initial("apart", (-.017, .003))
    m[2:4] = [.5, -.12]
    m[6] = .04
    z = state, m, q, v
    z = flow.step(z)
    f = flow.rhs(z)
    def energy(a):
        return flow.rhs(a, True)[19]
    step = 1.e-5
    for j, k in ((0, 2), (1, 3), (4, 7), (6, 9)):
        d = np.zeros(10)
        d[j] = step
        slope = (energy((z[0], z[1]+d, *z[2:]))-energy((z[0], z[1]-d, *z[2:])))/(2*step)
        assert abs(slope+f[1][k]) < 2.e-5


def test_frame_variation(flow):
    rng = np.random.default_rng(713)
    u = flow.initial("apart")[0]
    s = rng.normal(size=u.shape)+1j*rng.normal(size=u.shape)
    a = flow.chart.at([-.007, .002])[0, 14:18]
    h, e, grad = flow.frame.shift(u, a)
    assert e > 0.
    d = 1.e-6
    e1 = flow.frame.shift(u+d*s, a)[1]
    e2 = flow.frame.shift(u-d*s, a)[1]
    deriv = 2*np.vdot(s.reshape(-1, 2), h.reshape(-1, 2)*[1, -1]).real
    assert abs((e1-e2)/(2*d)-deriv) < 1.e-7
    for b, exact in zip(np.eye(4), grad):
        plus, minus = [flow.frame.shift(u, a+sign*d*b)[1] for sign in (1, -1)]
        assert abs((plus-minus)/(2*d)-exact) < 1.e-7


def test_packet_derivative_and_angular_torque(flow):
    state = flow.initial("together")
    after = flow.step(state)
    A, B = [flow.rhs(v, True) for v in (state, after)]
    assert A[0] < 1.e-12 < B[0]
    assert abs(A[19]-B[19]) < 3.e-6
    assert abs(B[7]) < 1.e-7
