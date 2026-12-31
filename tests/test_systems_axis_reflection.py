"""Recompute exchange signs from the charged, gauge, metric and optical operators."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

from bhsm.systems import charged_exchange as ce, field_exchange as fe, mixed_bends as mb
from bhsm.systems import timing_kinetic as kin, triad as tr, two_cap_charge as tc
from bhsm.systems.axis_reflection import reflect
from scripts import bhsm_fourth_columns as fc


def scaled(a, b):
    """Use the scale of each tested array, with an absolute floor for small entries."""
    return np.max(abs(a-b))/max(1., np.max(abs(a)), np.max(abs(b)))


@pytest.fixture(scope="module", params=(16, 24))
def modes(request):
    _, r, _, data, _, _ = fc.drv.inputs(request.param)
    sol = fc.pairs(r, data)
    fields = {(j,): w for j, w in r.fields.items()}
    fields.update({p: w.field for p, w in sol.items()})
    mb.extend(r)
    return r, fields


def test_independent_spin_basis_and_involution(modes):
    """The reference sidebands use Jacobi coefficients before radial synthesis."""
    r, fields = modes
    errors = []
    for j in (1, -1, 2, -2, 3, -3):
        a, b = reflect(fields[j,]), r.fields[j+3*np.sign(j)]
        assert a.key == b.key and a.z == b.z
        for name in tr.df.FIELDS:
            errors.append(scaled(getattr(a, name), getattr(b, name)))
        for u, v in zip(a.ket+a.bra, b.ket+b.bra, strict=True):
            assert u.key == v.key
            errors.extend((scaled(u.rows, v.rows), scaled(u.radial, v.radial)))
    for w in fields.values():
        double = reflect(reflect(w))
        assert double.key == w.key and double.z == w.z
        for name in tr.df.FIELDS:
            np.testing.assert_array_equal(getattr(double, name), getattr(w, name))
        for u, v in zip(double.ket+double.bra, w.ket+w.bra, strict=True):
            assert u.key == v.key
            np.testing.assert_array_equal(u.rows, v.rows)
            np.testing.assert_array_equal(u.radial, v.radial)
    print(r.n, "linear columns", max(errors))
    assert max(errors) < 2.e-12


def test_quadratic_raw_and_moving_exchange(modes, monkeypatch):
    """Recalculate torques, flux and moving cuts after transforming the waves."""
    r, fields = modes
    bg = r.bg
    means = tuple(p for p in tc.MEANS if len(p) <= 2)
    monkeypatch.setattr(tc, "MEANS", means)
    other = {p: reflect(f) for p, f in fields.items()}
    raw, edge = [], []

    def compare(a, b, sign):
        for j, s in enumerate(sign):
            raw.append(scaled(s*a[::-1, j, ::-1].conj(), b[:, j]))

    a, b = [tc.profiles(bg, f, means) for f in (fields, other)]
    ma, mbeta = [fe.maxwell_transport(bg, f) for f in (fields, other)]
    (va, ja), (vb, jb) = [ce.profiles(bg, f, means) for f in (fields, other)]
    for p in means:
        # Volume, signed density, tangential currents and y flux of signed number.
        raw.append(scaled(a[p][::-1, [0, 1, 3, 2, 4]].conj()*[1, -1, 1, 1, 1], b[p]))
        compare(ja[p], jb[p], [-1, -1, 1, 1, -1, -1, -1])
        compare(ma[p], mbeta[p], [-1, 1, -1, -1])
        signs = [-1 if j not in fe.EDGES else 1 for j in range(9)]
        compare(fe.components(bg, fields, p), fe.components(bg, other, p), signs)

    for high in (True, False):
        for y in (fe.pr.CUT, 2*fe.pr.CUT-1):
            x = y if high else 1-y
            _, lhs = ce.cap(bg, r.zs[:3], va, ja, x, high, means=means)
            _, rhs = ce.cap(bg, r.zs[3:], vb, jb, 1-x, not high, means=means)
            for p in means[1:]:
                edge.extend(scaled(-u[::-1].conj(), v) for u, v in zip(lhs[p], rhs[p], strict=True))
    print(r.n, "quadratic local, moving", max(raw), max(edge))
    assert max(raw) < 2.e-11 and max(edge) < 5.e-10


def test_orbit_reversal_and_mixed_drives(modes):
    """Apply the shift of plane labels and flight angle, comparing distinct solves."""
    r, _ = modes
    grid = kin.Orbits(r.response, 12, 64)
    run = NS(**{**vars(r), "grid": grid})
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    first = {k: mb.incident(run, k, v) for k in run.fields}
    half = grid.steps//2

    def exchange(x):
        return np.roll(x[:, ::-1], half, axis=0)

    np.testing.assert_allclose(grid.i0[::-1], grid.i0, atol=1.e-10, rtol=1.e-13)
    np.testing.assert_allclose(-exchange(v)[..., [0, 2, 1]], v, atol=1.e-13)
    errors, torques = [], []
    for j in tr.LABELS:
        x, y = first[j], first[3+j]
        for a, b in ((x.jet[0], y.jet[0]), (x.light, y.light)):
            mapped = 1j*exchange(a.conj())
            mapped[:half] *= -1  # the odd harmonic wraps by a half-period
            errors.append(scaled(mapped, b))

    for i, j in tr.BEATS:
        def torque(k, l):
            return -1j*first[k].light*first[l].jet[0]+1j*first[l].light*first[k].jet[0]
        torques.append(scaled(-exchange(torque(i, j).conj()), torque(i-3, j+3)))
    for sign in (1, -1):
        for i, j in mb.PAIRS:
            def source(k, l):
                return mb.optical_source(run, (k, sign*(3+l)), v, first)[:3]
            a, b = source(i, j), source(j, i)
            for idx, (x, y) in enumerate(zip(a, b, strict=True)):
                # Sum maps to sum. Difference maps to the negative difference.
                mapped = exchange(x.conj() if sign > 0 else -x)
                if idx == 2:
                    mapped = mapped[..., [0, 2, 1, 4, 3, 5]]
                errors.append(scaled(mapped, y))
    print(r.n, "optical fields and mixed drives, torque", max(errors), max(torques))
    assert max(errors) < 5.e-10 and max(torques) < 5.e-11
