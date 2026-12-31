"""Independent checks of the signed matter exchange and its time conventions."""
from hashlib import sha256
import json
from types import SimpleNamespace as NS

import numpy as np
import pytest

from bhsm.systems import charged_exchange as ce, two_cap_charge as tc
from scripts import bhsm_charged_exchange as driver


def saved():
    target = driver.TARGET
    doc = json.loads(target.read_bytes())
    assert doc["checkpoint"] == driver.BASE
    assert not doc["stability_proved"] and not doc["physical_prediction"]
    source = target.with_suffix(".npz")
    assert sha256(source.read_bytes()).hexdigest() == doc["sha256"]
    with np.load(source, allow_pickle=False) as data:
        return doc, dict(data)


@pytest.mark.parametrize("upper", [False, True])
def test_flux_and_swept_boundary_separately(upper):
    # Unit stationary content. A pure volume shift adds a calculable swept amount.
    x, w = np.polynomial.legendre.leggauss(27)
    bg = NS(y=(x+1)/2, w=w/2)
    zs = np.array([1+.05j, -3+.1j, -1+.15j])
    p, q = (-1, 1), (-1, -1, 1, 1)
    vol = {key: 0.*x for key in tc.MEANS}
    vol[()] = np.ones_like(x)
    vol[p] = x
    rows = {key: np.zeros((len(x), 7, 2), complex) for key in tc.MEANS}
    rows[()][:, :2] = 1.
    cut = .8 if upper else .2
    sign = -1 if upper else 1
    shift = cut*(1-cut)
    _, parts = ce.cap(bg, zs, vol, rows, cut, upper, 14)
    np.testing.assert_allclose(parts[p][4:6], sign*shift, atol=1.e-13)
    np.testing.assert_allclose(parts[q][4:6], -sign*(2*cut-1)*shift, atol=1.e-13)
    assert np.max(abs(parts[q][-2:])) < 1.e-13
    # Independently prescribe a conserved perturbation, F_y' + w rho = 0.
    rows[p][:, :2] = x[:, None, None]
    rows[p][:, 2:4] = .1*(bg.y*(1-bg.y))[:, None, None]
    _, parts = ce.cap(bg, zs, vol, rows, cut, upper, 14)
    np.testing.assert_allclose(parts[p][2:4], -sign*shift, atol=1.e-13)
    assert np.max(abs(parts[p][:2])) < 1.e-13
    assert np.max(abs(parts[q][-2:])) < 1.e-13


def test_angular_weights_include_spin_and_vacancy():
    y = np.linspace(.05, .95, 9)
    def wave(k, v):
        rows = np.zeros((len(y), 2, 2), complex)
        rows[:, 0, 0] = v
        return NS(key=k, rows=rows, radial=rows*0., y=y)
    ket = [wave((5, 0), 1.), wave((0, 5), 2.)]
    waves = {(): NS(bra=ket, ket=ket)}
    d = ce.densities(waves, ())
    np.testing.assert_allclose(d["rotation"][:, 0], 5.5-4*.5)
    np.testing.assert_allclose(d["rotation"][:, 1], .5-4*5.5)
    # A spatially varying velocity can couple unequal angular sidebands.
    right = [wave((6, 0), 1.), wave((1, 5), 0.)]
    left = [wave((4, 0), 0.), wave((-1, 5), 0.)]
    waves[(1,)] = NS(bra=left, ket=right)
    d = ce.densities(waves, (1,))
    np.testing.assert_allclose(d["rotation"][:, 0], 6.)


def test_independent_sinusoidal_potential_torque(monkeypatch):
    # In one column psi = (1+i e exp(i phi)) times the stationary phase.
    # V = 2 e cos(phi), so mean(-rho d_phi V) = -2 e^2.
    y = np.linspace(.1, .9, 7)
    vec = np.zeros((len(y), 3))
    mat = np.zeros((len(y), 3, 3))
    def cols(m):
        def wave(k, amplitude):
            w = np.zeros((len(y), 2, 2), complex)
            w[:, 0, 0] = amplitude
            return NS(key=k, rows=w, radial=w*0., y=y)
        return [wave((5+m, 0), {0: 1., 1: 1j, -1: 0.}[m]), wave((m, 5), 0)]
    bg = NS(y=y, S=np.ones_like(y), mu=1., A=vec, B=vec, ket=cols(0), bra=cols(0))
    def f(m):
        return NS(u=y*0, h=y*0, V=y*0+float(bool(m)), A=vec, B=vec, b=vec, br=vec,
                  q=mat, qr=mat, z=m, key=(m, 0), ket=cols(m), bra=cols(-m))
    p = (-1, 1)
    monkeypatch.setattr(tc, "MEANS", ((), p))
    second = f(0)
    for ket in second.ket+second.bra:
        ket.rows[:] = 0.
    _, rows = ce.profiles(bg, {(1,): f(1), (-1,): f(-1), p: second})
    np.testing.assert_allclose(rows[p][:, 0, 0], 6.5)
    np.testing.assert_allclose(rows[p][:, 4], 0.)
    np.testing.assert_allclose(rows[p][:, 5:, 0], -2.)
    np.testing.assert_allclose(rows[p][:, 5:, 1], 0.)


def test_endpoint_on_nonuniform_clock():
    zs = np.array([1+.015j, -3+.01j, -1+.02j])
    p = (-1, 1)
    lapse = dict.fromkeys(tc.MEANS, 0.)
    lapse.update({(): 1.2, p: .6})
    parts = dict.fromkeys(tc.MEANS[1:], 0.)
    parts[p] = 1.
    m = ce.marks(parts, zs, lapse, np.array([16., 0., 0.]))
    e = np.exp(.03*np.arange(3)*2*np.pi/1.2)
    np.testing.assert_allclose(m, e-.5*(e-1)*e, atol=1.e-14)


@pytest.mark.parametrize("n", [16, 24])
def test_signed_local_budgets_and_spatial_partition(n):
    doc, data = saved()
    result = doc["results"][str(n)]
    reg = result["regions"]
    np.testing.assert_allclose(reg["whole"]["stationary"][0], [5., -5.], atol=1.e-12)
    for label, item in reg.items():
        assert item["residual_envelope"] < 3.e-13
        assert item["projection_max"] < 3.e-18
        for key in ("change", "first", "impulses"):
            v = np.array(item[key])
            actual = v[..., :2, :]-v[..., 2:4, :]-v[..., 4:6, :]-v[..., 6:7, :]-v[..., 7:9, :]
            np.testing.assert_allclose(actual, v[..., 9:, :], atol=5.e-16)
        raw = data[f"{label}_{n}"]
        assert np.max(abs(raw[:, 6:8, 1])) == 0.  # cyclic psi, both canonical torques
    cells = ("high", "band_high", "exterior", "band_low", "low")
    total = sum(data[f"{label}_{n}"] for label in cells)
    # The unweighted fourth-order rows reach 3e9 on the two sides.
    # Test roundoff against the actual absolute sum and a separate launch bound.
    terms = sum(abs(data[f"{label}_{n}"]) for label in (*cells, "whole"))
    defect = abs(total-data[f"whole_{n}"])
    assert np.all(defect <= 4*np.finfo(float).eps*terms)
    weights = np.array([tc._factor(p, data[f"launch_{n}"]/16) for p in tc.KEYS])
    assert (2*defect*weights[:, None, None]).sum(axis=0).max() < 2.e-21
    assert abs(reg["whole"]["change"][0][1]) < 1.e-15
    assert max(abs(np.array(reg["high"]["change"])[-2:]).ravel()) < 1.e-15


@pytest.mark.parametrize("n", [16, 24])
def test_oriented_recovery_bounds_and_counterexamples(n):
    doc, data = saved()
    result = doc["results"][str(n)]
    zs, launch = data[f"zs_{n}"], data[f"launch_{n}"]
    lapse = dict(zip(tc.MEANS, data[f"lapse_{n}"], strict=True))
    for prefix, label in (("", "narrow"), ("wide_", "wide")):
        def read(side):
            return dict(zip(tc.KEYS, data[f"{prefix}{side}_{n}"], strict=True))
        x = driver.oriented(read("high"), read("low"))
        proof = driver.recovery(x, zs, lapse, launch)
        for name, row in proof["extended"].items():
            assert row["pairs"] == 194 and min(row["floors"]) > 0
            assert proof["first"][name]["floor"] > 0
        sign = result["signs"][label]["sum"]
        assert sign["kinetic"]["sign"] == sign["canonical"]["sign"] == "negative"
        assert sign["frame"]["sign"] == "negative"
        assert sign["kinetic_torque"]["sign"] == "negative"
    narrow = result["signs"]["narrow"]
    for region, quantity in (("high", "kinetic"), ("low", "kinetic"), ("sum", "kinetic_transport")):
        v = narrow[region][quantity]["pure"]
        assert min(v) < 0 < max(v)


def test_finite_mark_control_and_mean_have_different_signs():
    doc, _ = saved()
    info = doc["results"]["24"]
    assert info["regions"]["high"]["change"][1][0] < 0
    raw = np.array(info["optical_marks_change"])
    for tag, rec in info["finite"].items():
        y = np.array(rec["total_change"])
        assert y[0, 1, 0] > 0 and y[1, 1, 1] > 0
        if tag == "time":
            np.testing.assert_allclose(y, raw, rtol=.005)
