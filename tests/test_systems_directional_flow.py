"""Independent local identities and end-to-end controls for the directional comparison."""
import json

import numpy as np
import pytest

from scripts import bhsm_directional_flow as cli
from bhsm.systems import circulation_stress, directional_vertices as dv, directional_flux as fx


@pytest.fixture(scope="module")
def d():
    return cli.da.model(cli.load(cli.ROOT, "artifacts/systems/electron.json"), "base")


@pytest.fixture(scope="module")
def energy():
    return cli.load(cli.ROOT, "artifacts/systems/loop_charge.json")["results"][
        "releases"]["trials"]["equal_energy"]["energy"]


@pytest.fixture(scope="module")
def record():
    return json.loads((cli.ROOT/cli.OUTPUT).read_bytes())


def test_static_against_stationary_stress(d):
    p, a = d.p, d.p.r.a
    s = circulation_stress.tensor(a, p.stationary, a.solve()[1])
    for j in (1, 2, 3):
        flow = 2*a.w@(a.p[:, j]*np.sqrt(a.y/2)*s["flow1"])
        assert abs(flow-dv.Rotation(p.r, j).jet(p.target)[0]) < 1.e-9
    for vertex, (rr, b, c, shear) in zip(d.vertices[d.rx:], d.fields):
        work = a.w@(rr*s["pressure"]+b*s["p11"]+c*s["p22"]+2*shear*s["p12"])
        assert abs(work+vertex.jet(p.target)[0]) < 1.e-9


def test_rigid_combination_and_shift_constraint(d, energy):
    a = d.p.r.a
    rigid = dv.Rotation(d.p.r, 0)
    for x in (d.p.target, d.unpack(d.initial(energy))[0]):
        assert abs(rigid.jet(x)[0]-2*a.n) < 1.e-10
    for j in range(1, 4):
        f, df = a.p[:, j]/np.sqrt(2), a.dp[:, j]/np.sqrt(2)
        assert abs(2*a.w@(a.y*f*f)-1) < 1.e-12
        assert abs(a.w@(4*a.y**2*(1-a.y)*df**2)-2*j*(j+2)) < 1.e-10
    res = d.evaluate(d.initial(energy))
    assert abs(6*res["shift"][0]/d.p.gamma-res["load"][0]) < 1.e-11
    assert res["rotation"] > -res["scale"] > 0


def test_transverse_trace_curvature_and_norm(d):
    a = d.p.r.a
    y = a.y
    labels, _, values = dv.frames(a, 4)
    for j, cross in labels:
        (g, b, c, t), (gp, *_) = dv.shape(j, cross, y)
        assert max(abs(g+b+c)) < 1.e-12
        div = 2*y*(1-y)*gp+(1-y)*(g-b)-y*(g-c)
        assert max(abs(div)) < 1.e-10
        f, df, dd = dv.harmonic(j, y)
        lhs = -4*y*(1-y)*dd-8*(1-2*y)*df+8*f
        assert max(abs(lhs-4*(j+1)*(j+2)*f)) < 1.e-9
    gram = np.einsum("icn,jcn,n,c->ij", values, values, a.w, [1, 1, 1, 2])
    np.testing.assert_allclose(gram, np.eye(len(labels)), atol=1.e-12)


@pytest.mark.parametrize("index", [0, 1, 2, 3, 4])
def test_reciprocal_vertices(index, d, energy):
    rng = np.random.default_rng(17)
    x = d.unpack(d.initial(energy))[0].copy()
    n = 2*d.p.r.size
    noise, l, r = rng.normal(size=(3, len(x)))
    for v in (noise, l, r):
        v[n:] *= .001
    x += .002*noise
    vertex = d.vertices[index]
    _, flow, hess = vertex.jet(x)
    eps = 1.e-5
    left, fl, _ = vertex.jet(x-eps*l)
    right, fr, _ = vertex.jet(x+eps*l)
    assert abs(d.p.bracket(flow, l)-(right-left)/(2*eps)) < 1.e-6
    assert abs(d.p.bracket((fr-fl)/(2*eps), r)-hess(l, r)) < 1.e-5
    assert abs(hess(l, r)-hess(r, l)) < 1.e-9


def test_moving_constraint_and_power(d, energy):
    z = d.initial(energy)
    z += 1.e-5*np.random.default_rng(134).normal(size=len(z))
    a = d.evaluate(z)
    eps = 1.e-6
    l, r = [d.evaluate(z+step*a["dz"]) for step in (-eps, eps)]
    def rate(key):
        return (r[key]-l[key])/(2*eps)
    assert abs(rate("total")) < 1.e-6
    assert abs(rate("weight")-sum(a["rate"])) < 1.e-8
    assert abs(rate("u")-a["du"]) < 1.e-9
    p = d.p
    m = p.mass(d.unpack(z)[0])[0]-p.m0
    assert abs(p.b*rate("du")+p.K*a["u"]+p.D*a["h"]-m) < 1.e-6
    assert abs(rate("ray_energy")-a["ray_work"]) < 1.e-9
    assert max(abs(rate("waves")-a["pressure_work"])) < 1.e-9
    flip = np.ones_like(z)
    x, _, v, _, speed = d.unpack(flip)
    _, imag, _, w = p.r.unpack(x)
    for t in (imag, w, v, speed):
        t[:] = -1
    np.testing.assert_allclose(d.evaluate(flip*z, False), -flip*a["dz"], atol=1.e-11)


def test_total_energy_matches_both_phases(d):
    for sign in (-1, 1):
        z, value = d.balanced(sign)
        state = d.evaluate(z)
        assert abs(state["total"]-d.p.energy) < 1.e-10
        assert abs(state["charge"]) < 1.e-10
        assert value < d.p.energy


def test_coupled_ray_matrices(d):
    for k, radial in zip((2, 4), d.p.f):
        gram = d.blocks[k]
        c = d.C[:, d.k == k]
        np.testing.assert_allclose(c@c.T, gram, atol=1.e-8)
        assert abs(gram[0, 0]-radial) < 1.e-8
        assert np.max(abs(gram[2:4])) < 1.e-8
    assert abs(d.blocks[2][0, 1]+162.60519605) < 1.e-6
    assert fx.intensity_margin(d) > 1.e5


def test_boundary_wave_sign_from_integrated_operator(d):
    cut = .75
    x, w = np.polynomial.legendre.leggauss(36)
    y = cut+(1-cut)*(x+1)/2
    fields = np.array([dv.shape(j, cross, y)[0] for j, cross in d.labels])/d.norms[:, None, None]
    gram = (1-cut)/2*np.einsum("icn,jcn,n,c->ij", fields, fields, w, [1, 1, 1, 2])
    n = len(fields)
    data = dict(speed=np.repeat(np.eye(n), n, axis=0), d=np.tile(np.eye(n), (n, 1)))
    flux = cli.da.wave_crossing(d, data, cut).reshape(n, n)*d.p.gamma
    assert abs(flux[0, 2]) > .1
    np.testing.assert_allclose(flux-flux.T, gram*(d.omega2[None, :]-d.omega2[:, None]), atol=1.e-10)


def test_ray_energy_normalization_and_recurrence(d):
    x, w = np.polynomial.legendre.leggauss(48)
    p, m = np.meshgrid(x, x)
    a, (_, z) = fx.dual(d, p, m), fx.ray_weight(d, p, m)
    for k in d.blocks:
        b = a[..., d.k == k]
        gram = 2*k*k*np.einsum("abi,abj,ab->ij", b, b, z*np.outer(w, w)/4)
        np.testing.assert_allclose(gram, np.eye(b.shape[-1]), atol=1.e-11)
    np.testing.assert_allclose(fx.crossing_forms(d, .75, 32), fx.crossing_forms(d, .75, 48), atol=1.e-10)
    out, back = fx.crossing_forms(d, .5)
    np.testing.assert_allclose(out, back, atol=1.e-12)
    r, v = np.random.default_rng(15).normal(size=(2, len(d.k)))
    out, back = fx.free_return(d, r, v)
    assert abs(out-back) < 1.e-10 and out > 0


def test_stationary_rank_and_wider_work(d, record):
    assert cli.da.linear(d) == record["results"]["linear"]["base"]
    assert cli.da.mixed(d) == record["results"]["wider_probe"]


def test_short_forward_path(d, energy, record):
    path = d.history(d.initial(energy), cycles=1, count=64)
    for key in ("weight", "charge", "ray_energy"):
        ref = record["results"]["cases"]["base"]["trace"][key]
        np.testing.assert_allclose(path[key], ref[:65], atol=2.e-8, rtol=0.)


def test_projection_and_claim_limits(record):
    assert not any(record[key] for key in ("physical_prediction", "FULL_BHSM_COMPLETE", "formal_promotion"))
    assert record["inputs_sha256_lf"] == cli.INPUTS
    r = record["results"]
    assert not r["physical_capture_derived"] and not r["full_metric_solved"]
    assert r["original_angular_growth"] > 0
    cases = r["cases"]
    for name in ("base", "matched", "reverse", "broad"):
        assert cases[name]["weight_range"][1] < .1
        assert cases[name]["charge_range"][0] < 0
    for name in ("push", "push_fine"):
        assert cases[name]["weight_range"][0] > .999
        assert cases[name]["charge_range"][0] > .962
    assert cases["base"]["cycle_weight"][-1] > r["radial_only"]["final"]
