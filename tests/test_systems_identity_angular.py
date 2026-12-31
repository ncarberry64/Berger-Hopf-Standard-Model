"""Angular contact recoil, radial reversal, and the unprojected current."""
import json

import numpy as np
import pytest

from bhsm.systems import identity_angular as angular
from bhsm.systems import sustain_history as saved
from bhsm.systems.circulation_moving import Linked
from bhsm.systems.selection_radial import lower_mass_matrix


@pytest.fixture(scope="module")
def data():
    e = saved.load("electron")
    cuts = {1174: saved.load("parent_patterns_history"),
            1430: json.loads((saved.ROOT/saved.FOLDER/"sustained_motion_history.json").read_bytes())}
    layer = saved.model(e, cuts[1174]["trials"]["e"]["model"]["mu"]).layer
    return layer, cuts, angular.audit(e, cuts)


def test_contact_in_the_original_coordinates(data):
    layer, _, result = data
    m, s = layer.loop, layer.skin
    load, first, second, odd = angular.kernels(layer)
    rng = np.random.default_rng(82)
    gap = rng.normal(size=layer.n)
    gap[1] = 0.
    # Apply the free optical and elastic generators in their original spaces.
    ell, v = -m.q@gap, load@gap/layer.mass
    p = np.zeros_like(v)
    zeros = np.zeros_like(ell)
    for expected in (np.zeros_like(m.a), first@gap, second@gap):
        left, right = layer.shifted(0*m.a, ell, zeros, v)
        np.testing.assert_allclose((left-right)/layer.unit, expected, atol=1.e-13)
        ell, p, v = -m.rot@ell, v, -s.k2*p
    reverse = np.where(odd, -gap, gap)
    np.testing.assert_allclose(gap@m.q@gap, reverse@m.q@reverse)
    np.testing.assert_allclose(load@reverse, load@gap, atol=1.e-13)
    np.testing.assert_allclose(first@reverse, -first@gap, atol=1.e-13)
    assert result["ranks"] == dict(load=8, load_and_first=15, visible_second=7)


def test_saved_cuts(data):
    _, _, result = data
    for turn, sign in (("1174", -1), ("1430", 1)):
        for row in result["cases"][turn].values():
            assert row["reflection_error"] < 1.e-13 and row["load_norm"] > 1.e-4
            assert row["first"]["local_crossing"] > 1.e-6
            for k in ("second", "second_visible"):
                assert sign*row[k]["local_crossing"] > 1.e-5
                assert row[k]["maxwell_drive_norm"] > 1.e-7
                assert 1.e-9 < abs(row[k]["projected_torus_leak"]) < 1.e-6
    assert result["angular_charge_mode"] == result["immediate_shift"] == 0
    assert not result["encapsulation_proved"] and not result["physical_prediction"]


@pytest.mark.parametrize("turn", [1174, 1430])
@pytest.mark.parametrize("key", ["first", "second", "second_visible"])
def test_dealiased_tangent_on_same_frozen_fields(data, turn, key):
    """Resolve the product once, leaving the archived charged and Maxwell data intact."""
    layer, cuts, report = data
    r = layer.r
    a = Linked(r.a.electron, r.a.n, order=r.a.order, grid=192)
    cut = cuts[turn]["trials"]["e"]
    state = np.asarray(cut["state"])[:layer.size]
    x, y, p, _ = r.unpack(state)
    c = x+1j*y
    _, _, memory, _, v, *_ = angular.parts(layer, np.asarray(cut["state"]))
    h = (np.asarray(cut["trace"][0][:layer.n])-memory-layer.skin.u@v)/(4*np.pi)
    load, first, second, _ = angular.kernels(layer)
    shift = {"first": first@h, "second": second@h,
             "second_visible": second@(6*layer.skin.u@(load@h))}[key]
    result = report["cases"][str(turn)]["e"][key]
    fp = a.dp[:, 1:len(shift)+1]@shift/np.sqrt(2)
    f = a.p[:, 1:len(shift)+1]@shift/np.sqrt(2)
    scalar = a.v[:, r.scalar]@(shift@(layer.cross@p))
    avg = (a.n+.5)*f-.5*f[::-1]+scalar
    t, z = a.y, 1-a.y
    diag = .5*t*z*(fp-fp[::-1])
    off = .5*np.sqrt(t*z)*(t*fp+z*fp[::-1])
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    du = -1j*((avg+diag)[:, None]*u+off[:, None]*d)
    dd = -1j*((avg-diag)[:, None]*d+off[:, None]*u)
    np.testing.assert_allclose((u.conj()*du+d.conj()*dd).real, 0., atol=1.e-15)
    wide = Linked(a.electron, a.n, order=a.order+max(r.scalar), grid=len(a.y))
    for frame in (a, wide):
        def project(upper, lower):
            rows = (frame.u.T@(a.w[:, None]*upper), frame.d.T@(a.w[:, None]*lower))
            return np.vstack(rows).T.ravel()
        base, tangent = project(u, d), project(du, dd)
        leak = 2*np.vdot(tangent, base-2*lower_mass_matrix(frame)@base).real
        u0, d0 = angular.mid(frame, base)
        u1, d1 = angular.mid(frame, tangent)
        zspin = np.array([1., -1.])
        crossing = 4*(np.vdot(u1, zspin*d0)+np.vdot(u0, zspin*d1)).imag
        column = "projected_crossing" if frame is a else "local_crossing"
        assert crossing == pytest.approx(result[column], rel=2.e-8, abs=1.e-13)
        target = result["projected_torus_leak"] if frame is a else 0.
        assert leak == pytest.approx(target, rel=2.e-8, abs=1.e-13)
