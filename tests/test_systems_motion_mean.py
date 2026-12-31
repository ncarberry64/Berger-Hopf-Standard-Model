"""Independent algebra and transport checks for the charge-to-mean estimate."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import motion_mean as mm
from bhsm.systems.organize_flow import environment
from bhsm.systems.recirc_loop import T


@pytest.fixture(scope="module")
def electron():
    return json.loads(Path("artifacts/systems/electron.json").read_bytes())


@pytest.fixture(scope="module")
def layer(electron):
    return environment(electron, 5, 7, 10)


def test_two_moment_estimates(layer):
    cert = mm.certificates(layer)
    assert cert["charge_upper"] < .714
    assert cert["weight_upper"] < .706
    assert cert["signal_upper"] < 20.43
    assert 294000 < cert["norm"] < 295000
    assert .00000757 < cert["read_scale"] < .00000758
    # Independently bound the linear combinations using the instantaneous angular generator.
    rng = np.random.default_rng(48)
    r = layer.r
    q = np.eye(r.size)-2*r.mass
    levels = mm.Levels(layer)
    p = levels.p[:, levels.first]
    d = mm.geometry(layer)
    budget = levels.p@np.diag((10.101-2*levels.e)/.8)@levels.p.T
    probe = -d.T@layer.loop.read
    assert max(abs(d.T@cert["direction"]-mm.CHARGE)) < 1.e-9
    for _ in range(40):
        y = rng.normal(size=r.a.field_order)
        radius = rng.uniform(0., 9.)
        field = y/np.linalg.norm(y)*radius*np.sqrt(r.a.lam/r.omega2)
        angular = 2*(layer.spin+np.einsum("jk,kil->jil", layer.cross@field, r.v))
        for w, target, key, beta in (
                (mm.CHARGE, q, "charge_upper", .00045),
                (mm.OCCUPATION, np.outer(p, p), "weight_upper", .00256),
                (probe/probe[0], 13*q+16*np.outer(p, p), "signal_upper", .014)):
            mat = target-np.einsum("j,jil->il", w, angular)
            assert np.linalg.eigvalsh(mat+beta*budget)[-1]-beta*radius**2 < cert[key]


def test_quadrature():
    t, weights, integrate = mm.quadrature(6, 13)
    basis = np.stack([(t/T)**i for i in range(6)], axis=1)
    assert max(abs(weights@basis-1/np.arange(1, 7))) < 1.e-13
    assert np.max(abs(integrate(basis)-basis*t[:, None]/np.arange(1, 7))) < 1.e-13


def test_steady_trace_reconstructed(layer):
    m = layer.loop
    first = np.linspace(.04, -.01, layer.degree)
    speed = -.3
    g = layer.u*speed-m.k@first
    left = m.bulk@g
    z = np.r_[np.zeros(layer.size), left, np.zeros(2*layer.n+layer.degree+1)]
    trace = np.tile(np.r_[g, first, np.zeros(4)], (193, 1))
    data = dict(model=dict(cells=192, eps=.25), state=z, trace=trace, turns=1)
    _, check = mm.endpoint(layer, data)
    assert max(check["memory_mismatch"], check["sky_mismatch"]) < 1.e-13


def test_exponential_incoming_trace(layer):
    # h(a,t)=exp(gamma*(a-t))*v, orthogonal at contact to every material velocity.
    # With w1 zero its weighted moments supply the full contacting endpoint correction.
    m, u = layer.loop, layer.skin.u
    v = np.random.default_rng(52).normal(size=layer.n)
    v -= u@np.linalg.solve(u.T@m.q@u, u.T@m.q@v)
    rate = np.log(2)/T
    grid = np.linspace(-T, 0., 193)
    sky = np.exp(-rate*grid[:, None])*v
    trace = np.column_stack((sky, np.zeros((len(grid), layer.degree+4))))
    # The integral of exp((gamma-R)*a) over one flight is (gamma-R)^(-1).
    left = np.linalg.solve(rate*np.eye(layer.n)-m.rot, m.q@v)/T
    z = np.r_[np.zeros(layer.size), left, np.zeros(2*layer.n+layer.degree+1)]
    data = dict(model=dict(cells=192, eps=.25), state=z, trace=trace, turns=1)
    corr, check = mm.endpoint(layer, data)
    assert check["sky_mismatch"] < 1.e-12 and check["memory_mismatch"] < 1.e-12
    assert max(abs(-rate*corr-layer.l1@(m.k.T@left)/m.scale)) < 1.e-12


def test_saved_origin(electron):
    record = json.loads(Path("artifacts/systems/level_exchange_history.json").read_bytes())
    report = mm.audit(electron, record)
    assert report["first"] == 289 and report["last"] == 432
    assert report["min_trip_mean"] > mm.CAP
    assert report["long_window_term"] > 2.6e-7
    layer = environment(electron, 5, 7, 10)
    a, low = mm.endpoint(layer, record["restart"], 5)
    b, high = mm.endpoint(layer, record["restart"], 8)
    assert max(abs(a-b)) < 1.e-13
    # Quadrature refinement of the same recorded spline does not erase its mismatch.
    assert .00042 < high["sky_mismatch"] < .00043
    assert 1.e-5 < high["memory_mismatch"] < 1.1e-5
    assert high == low


def test_geometric_mean_and_signed_probe(electron):
    folder = Path("artifacts/systems")
    start = json.loads((folder/"level_exchange_history.json").read_bytes())["restart"]
    new = json.loads((folder/"motion_history.json").read_bytes())
    rows = new["periods"]
    result = mm.measure(electron, rows, start, new["restart"])
    assert result["end_error"] < 6.e-10
    assert max(abs(np.array(result["end_term"]))) > 7.e-8
    assert result["mean_ground"] > mm.WEIGHT_CAP
    assert result["mean_contrast"] > mm.CAP
    assert 0 < result["charge_estimate"] < result["weight_estimate"] < result["measured_norm"]
    assert 2.4e-5 < result["signal_estimate"] < result["observed_signal"]
    assert abs(np.mean([row["geometric_signal"][1] for row in rows])-result["observed_signal"]) < 1.e-12
    assert result["end"]["sky_mismatch"] > result["start"]["sky_mismatch"]
