"""Moving current and stress resolve hidden scalar response in the optical model."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import response_occupation as ro
from bhsm.systems.channel_covariance import comm, occupied, X, Y, Z
from bhsm.systems.channel_impulse import kick


@pytest.fixture(scope="module")
def saved():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())

    return (read("electron"), read("operation_muon_family_pauli_20261215")["family"],
            read("charged_channels_history")["trials"])


def test_latest_contacts_and_two_contrasts(saved):
    record = ro.audit(*saved)
    for case in record["cases"].values():
        assert sum(case["rate_parts"]) == pytest.approx(case["scalar_rate"])
        assert sum(case["slope_parts"]) == pytest.approx(case["scalar_impulse_slope"])
    e = record["cases"]["e"]
    assert e["hopf_current"] == pytest.approx(1.48304610)
    assert e["scalar_impulse_slope"] == pytest.approx(31.30070255)
    assert record["original_contrast"]["hopf_third"] == pytest.approx(-5.62846149)
    h = record["magnetic_null_contrast"]
    assert h["from_pressure"] == pytest.approx(3.5687421)
    assert h["from_current"] == h["bare_max_third"] == h["strain_vertex_max_third"] == 0
    assert not record["pauli_moment_derived"] and not record["physical_occupation_selected"]
    with pytest.raises(ValueError, match="1156"):
        ro.cut(saved[0], dict(saved[2]["e"], turns=1154))


def test_another_radial_cut_with_independent_fields(saved):
    layer = ro.model(saved[0], .3, 7, 8).layer
    a, levels = layer.r.a, ro.Levels(layer)
    rng = np.random.default_rng(781)
    p = .01*rng.normal(size=a.field_order)
    strain = .05*rng.normal(size=4)
    raw, mixed, q, terms = ro.projection(layer, levels, p, strain)
    d = (np.diag(levels.e[:a.m])-np.einsum("i,ijk->jk", p, raw)
         +np.einsum("i,ijk->jk", strain, q))
    np.testing.assert_allclose(sum(terms), d, atol=1.e-9)
    basis = levels.p[:a.m, :a.m]
    hidden = basis.T@ro.null_direction(a)@basis
    assert np.linalg.norm(hidden, 2) <= 1 and abs(np.trace(hidden)) < 1.e-12
    for m in (raw, mixed):
        np.testing.assert_allclose(np.trace(m@hidden, axis1=-1, axis2=-2), 0, atol=1.e-11)
    assert np.trace(np.diag(levels.e[:a.m])@hidden) == pytest.approx(2*np.sqrt(7))


def test_probe_rotation_recovers_unforced_rate(saved):
    e, _, trials = saved
    case, (layer, levels, _, _, fields) = ro.cut(e, trials["tau"])

    def value(theta):
        c = levels.amplitudes(kick(layer, trials["tau"]["state"], theta)[:layer.size])
        u, w = np.split(c, 2)
        d = sum(fields[-1])
        return 2*np.real(u.conj()@d@u-w.conj()@d@w)
    # The difference at +/- pi/4 is the exact angle derivative at zero.
    assert value(-np.pi/4)-value(np.pi/4) == pytest.approx(case["scalar_rate"], abs=1.e-10)


def test_cubic_contrast_survives_responding_fields(saved):
    # Direct right derivatives in a small noncommuting example. The diagonal field
    # sees current and scalar source, the scalar also sees its own first moment.
    t, r, area = ro.weights(saved[1])
    x = .91
    probe, current = np.kron(X, np.eye(2)), np.kron(Z, Z+.7*X)
    lateral = np.kron(Z, Y+X)
    bare = np.kron(np.eye(2), X)+np.kron(Z, Z+.3*Y)
    assert np.linalg.norm(comm(current, bare)) > 1

    def run(sign, coupling):
        n = np.stack([sum(np.kron(occupied(ri, s)[sign], (np.eye(2)+s*Z)/2)
                          for s in (1, -1)) for ri in r])

        def feedback(z):
            p0, p1 = z.sum(axis=0), np.einsum("i,ijk->jk", t, z)
            load = np.trace(current@p0)*lateral+np.trace(probe@p0)*current
            return coupling*(load+t[:, None, None]*np.trace(probe@p1)*probe)

        h = bare+x*t[:, None, None]*probe+feedback(n)
        dn = -1j*comm(h, n)
        dh = lateral+.31*t[:, None, None]*probe+feedback(dn)
        ddn = -1j*(comm(h, dn)+comm(dh, n))
        ddh = current+feedback(ddn)
        d3n = -1j*(comm(h, ddn)+2*comm(dh, dn)+comm(ddh, n))
        return np.array([np.trace(current@z.sum(axis=0)) for z in (n, dn, ddn, d3n)])
    first = run(0, .23)
    assert abs(first[-1]-run(0, 0.)[-1]) > .01
    np.testing.assert_allclose(first-run(1, .23), [0, 0, 0, -32*x**3*area*t.sum()], atol=1.e-10)
