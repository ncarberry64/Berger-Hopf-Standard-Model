"""Check the mixed angular harmonics, including the independent longitudinal equation."""
import json
import numpy as np
import pytest
from scripts import bhsm_mixed_bends as drv

mb = drv.mb


@pytest.fixture(scope="module", params=[16, 24])
def state(request):
    n = request.param
    doc = json.loads(drv.TARGET.read_bytes())
    assert doc["checkpoint"] == drv.BASE
    assert not doc["stability_proved"] and not doc["physical_prediction"]
    archive = doc["results"][str(n)]
    _, r, _, _, launch, digest = drv.prev.inputs(n)
    assert archive["inputs_sha256_lf"] == digest
    np.testing.assert_array_equal(launch, archive["launch"])
    return r, archive


def test_mixed_solutions_and_unused_rows(state):
    r, arch = state
    rows = arch["rows"]
    assert len(rows) == 18
    assert {(tuple(c["key"]), tuple(c["labels"])) for c in rows} == {
        ((1, sign), p) for sign in (1, -1) for p in mb.PAIRS}
    for row in rows:
        assert row["norm_spin"] > 0
        assert min(row["norms"].values()) > 0
        assert row["checks"]["retained"] < 2.e-11
        assert row["checks"]["charge"] < 3.e-16
        assert row["checks"]["trace"] < 5.e-9
        assert np.linalg.norm(row["rigid"]) < (8.e-8 if r.n == 16 else 8.e-9)
        g = np.asarray(row["gradient"])@[1, 1j]
        assert g.shape == (5, 6)
        assert np.isclose(row["gradient_error"], abs(g.sum(axis=0)).max(), atol=1.e-17)
    worst = max(rows, key=lambda c: c["gradient_error"])
    assert worst["labels"] == [2, 2]
    assert 1.e-6 < worst["gradient_error"] < (5.e-3 if r.n == 16 else 5.e-6)
    assert max(c["gradient_error"] for c in rows if 2 not in c["labels"]) < (
        1.2e-8 if r.n == 16 else 4.e-12)


def test_previous_single_frequency_limit(state):
    """The original coupled calculation used only the third harmonic on each axis."""
    r, arch = state
    old = json.loads(drv.TARGET.with_name("deformation.json").read_bytes())["results"]["scan"][-1]
    for sign in (1, -1):
        c = mb.load(r, sign, ((3, 3),), arch, motions=False)[3, 3]
        ref = next(row for row in old["sectors"] if row["key"] == [1, sign])
        assert abs(c.z-complex(*ref["frequency"])) < 2.e-12
        np.testing.assert_allclose(np.linalg.norm(c.wave[c.test.ix.q]), ref["norms"]["q"],
                                   rtol=1.e-6)
        assert c.field.key == (1, sign) and c.mirror.key == (-1, -sign)
        assert c.mirror.z == -c.field.z.conjugate()
        np.testing.assert_array_equal(c.mirror.q, c.field.q.conj())
        assert c.mirror.ket[0].key == c.field.bra[0].key


def test_combined_shear_sign_and_trial(state):
    r, arch = state
    avg, change = mb.mixed_forms(r, arch)
    proof = mb.certificate(*change)
    assert proof["lower"] > 3.e-11 and proof["relative"] > .12
    # Neither channel individually has to be positive on arbitrary tensor vectors.
    assert np.linalg.eigvalsh(change[1])[0] < 0
    initial, delta = mb.combine(*avg), mb.combine(*change)
    assert np.linalg.eigvalsh(delta)[0] > proof["lower"]
    A, B = mb.trial(arch["launch"])
    p = np.outer(A, B).ravel()
    q = np.outer(A, B.conj()).ravel()
    expected = p.conj()@change[0]@p + q.conj()@change[1]@q
    np.testing.assert_allclose(p.conj()@delta@p, expected, rtol=1.e-13)
    lo = (p.conj()@initial@p).real
    assert 3.5e-15 < lo < 4.e-15
    assert .005 < expected.real/lo < .006
    checks = mb.diagnostic(r, arch)
    assert max(c["any_phase_launch_bound"] for c in checks) < (3.1e-11 if r.n == 16 else 1.5e-14)
    for c in checks:
        assert c["launch_max_residual"] <= c["any_phase_launch_bound"]
    np.testing.assert_allclose(sum(c["square"]["q"]["change"] for c in checks), expected.real,
                               rtol=1.e-13)


def test_direct_temporal_integral():
    """Check both proper-time means at independently integrated quadrature nodes."""
    bg = mb.NS(w=np.array([.4, .6]), S=np.array([1.04, 1.15]))
    freq = np.array([1+.025j, 2+.04j])
    field = np.array([[.5, 1j], [1j, 3.]])
    p = np.array([2+1j, -.4])
    first, change = mb.mean_forms(bg, freq, field)
    wt = bg.w*bg.S**3
    wt /= wt.sum()
    x, w = np.polynomial.legendre.leggauss(72)
    def average(j):
        t = (x+1+2*j)*np.pi/(wt@bg.S)
        motion = (p*np.exp(-1j*np.outer(t, freq)))@field
        return w@(abs(motion)**2@wt)
    np.testing.assert_allclose(p.conj()@first@p, average(0), rtol=1.e-13)
    np.testing.assert_allclose(p.conj()@change@p, average(1)-average(0), rtol=1.e-13)


def test_mixed_proper_contrasts(state):
    """Include the changing volume and orthonormal frame in the mixed coefficients."""
    r, archive = state
    a, b = mb.trial(archive["launch"])
    p = np.outer(a, b).ravel()
    fields = mb.contrasts(r, archive)
    thresholds = dict(charge=6.5e-10, shear=1.8e-17, em=1.4e-15)
    for key, (avg, change) in fields.items():
        first = (p.conj()@mb.combine(*avg)@p).real
        diff = (p.conj()@mb.combine(*change)@p).real
        assert .005 < diff/first < .006
        assert thresholds[key] < mb.fixed_bound(archive["launch"], change) <= diff


def test_independent_crossed_solutions_transform(state):
    from bhsm.systems.axis_reflection import reflect
    r, archive = state
    for sign in (1, -1):
        cases = mb.load(r, sign, mb.PAIRS, archive, motions=False)
        for (i, j), c in cases.items():
            x = reflect(c.field)
            y = cases[j, i].field if sign == 1 else cases[j, i].mirror
            assert x.key == y.key and x.z == y.z
            for name in ("q", "u", "h", "b", "D", "B"):
                v, w = getattr(x, name), getattr(y, name)
                assert abs(v-w).max() < 3.e-9*max(1., abs(v).max())
            for v, w in zip(x.ket+x.bra, y.ket+y.bra, strict=True):
                assert abs(v.rows-w.rows).max() < 5.e-8*max(1., abs(v.rows).max())
