"""Independent checks on the reconstructed data, the constrained solve and the feedback."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import deformation as cd, deformation_fields as df
from bhsm.systems import deformation_matter as matter, deformation_spin as spin
from bhsm.systems import deformation_return as ret, deformation_solve as solve
from bhsm.systems import timing_series, timing_feedback
from scripts.bhsm_deformation import inputs


@pytest.fixture(scope="module")
def record():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/"deformation.json").read_bytes())


@pytest.fixture(scope="module")
def start():
    r, _, z, v, _ = timing_feedback.resume(inputs())
    return solve.start(r, v, z, (30, 40))


def test_unchanged_linear_equations_with_independent_electric_rows(start):
    run = start
    bg, d, w = run.bg, run.response.d, run.w
    tr = matter.transitions(bg, df.A, run.z, 0, run.response.p.mode)
    base = df.NS(trans=tr, tests=run.first, matrix=solve.field_matrix(bg, run.first),
                 interaction=matter.vertex(bg, run.first, tr))
    recovered, c = ret.recover(run, base, w, np.zeros(run.first.ix.size))
    for name in df.FIELDS:
        np.testing.assert_allclose(getattr(recovered, name), getattr(run.fields[df.A], name),
                                   atol=2.e-12, rtol=0.)
    assert max(abs(base.interaction@c+tr.diag*w[:d.n])) < 1.e-10
    assert max(abs((base.matrix@c+base.interaction.conj().T@w[:d.n])[run.first.ix.m:])) < 1.e-9


def test_local_jet_factorization(start):
    tests = df.select(start.first, np.r_[1, 24, 39, 61, 71, 95, 165, 309], True, True)
    small, proj = matter.local_basis(tests)
    density = spin.stationary(start.bg)
    for degree in (1, 2, 3):
        waves = list(start.fields.values())[:degree]
        reference = spin.contract(spin.op(start.bg, [tests, *waves]), density)
        local = spin.contract(spin.op(start.bg, [small, *waves]), density)
        np.testing.assert_allclose(reference, np.einsum("yij,yj->yi", proj, local), atol=2.e-12)


def test_psi_axis_and_unconstrained_sidebands(start):
    bg = start.bg
    z = -start.z.conjugate()
    tr = matter.transitions(bg, df.B, z, start.response.orders[1]+1)
    field = start.fields[df.B]
    for j, trial in enumerate(tr.rows):
        owner = j//2
        wave = field.bra[owner] if j % 2 else field.ket[owner]
        data = spin.bilinear(wave, trial) if j % 2 else spin.bilinear(trial, wave)
        amp = bg.w@data["rho"]
        rho = (spin.bilinear(bg.ket[owner], trial) if j % 2 else spin.bilinear(trial, bg.ket[owner]))
        drive = matter.integrate(bg, spin.op(bg, [field]), rho)
        assert max(abs(tr.diag[tr.slices[j]]*amp+(-1)**owner*drive)) < 1.e-10


def test_condensed_electric_source_independent(start):
    d, t = start.response.d, start.first
    tr = matter.transitions(start.bg, df.A, start.z, 0, start.response.p.mode)
    base = df.NS(trans=tr, tests=t, matrix=solve.field_matrix(start.bg, t),
                 interaction=matter.vertex(start.bg, t, tr))
    rng = np.random.default_rng(140)
    f = rng.standard_normal(t.ix.size)+1j*rng.standard_normal(t.ix.size)
    x, direct = ret.condense(start, base, f, np.zeros(d.n))
    ix, a = t.ix, start.bg
    dl = a.lam*f[ix.V]/np.sqrt(t.lap)
    dv = dl/np.sqrt(t.lap)+a.lam*f[ix.L]/np.sqrt(t.lap)
    np.testing.assert_allclose(x[:d.n], start.response.p.mode.R.T@dv, atol=1.e-11, rtol=0.)
    assert abs(direct-a.gamma*f[0]) < 1.e-12


def test_all_second_harmonics_restored_without_optical_solve(record):
    fine = record["results"]["scan"][-1]
    run, sol, third = cd.resume(inputs(), fine)
    assert set(sol) == set(df.EVEN)
    size = cd.deformation_size.audit(run, sol)
    marker = cd.deformation_marker.marker(run, sol, third)
    for key in ("circle", "positive_charge", "rate"):
        np.testing.assert_allclose(marker[key], fine["marker"][key], atol=1.e-8, rtol=0.)
    np.testing.assert_allclose(size["curvature"], fine["geometry"]["curvature"], atol=2.e-9, rtol=0.)
    assert size["relative_area"] < 0 and marker["positive_charge"][0] < 0


def test_direct_and_transpose_dipole_check(record, start):
    d, z = start.response.d, start.z
    fine = record["results"]["scan"][-1]
    rhs = np.zeros(len(d.h), complex)
    rhs[np.r_[:d.c, d.s:len(rhs)]] = np.asarray(fine["third"]["condensed_rhs"])@[1., 1j]
    z3 = z+2j*z.imag
    x = timing_series.forced(d, z3, rhs[:, None])[:, 0]
    # The physical Jacobi packets are independent of the signs chosen by
    # the eigensolver. Negative sidebands store conjugate amplitudes.
    mode = start.response.p.mode
    for j, ((_, basis), packet) in enumerate(zip(mode.sectors, fine["third"]["spin"], strict=True)):
        spin = basis@x[mode.cuts[j]:mode.cuts[j+1]]
        physical = spin if packet["ket"] else spin.conj()
        np.testing.assert_allclose(physical, np.asarray(packet["coefficients"])@[1., 1j],
                                   rtol=1.e-10, atol=1.e-10)
    defect = timing_feedback.dipole(start.response, x, z3)+complex(*fine["third"]["direct_scale_dipole"])
    assert abs(defect) < 1.e-8
    assert abs(defect-complex(*fine["dipole"])) < 1.e-10
    np.testing.assert_allclose(np.sum(fine["dipole_parts"], axis=0), fine["dipole"], atol=1.e-12)
    np.testing.assert_allclose(np.sum(fine["charged_parts"], axis=0), fine["timing"]["rate"][0], atol=1.e-10)


def test_interpretation(record):
    r = record["results"]
    assert record["turns"] == 1432 and record["additional_trips"] == 0
    assert not any(record[k] for k in ("physical_prediction", "full_gravity_solved",
                                       "stability_proved", "encapsulation_proved", "FULL_BHSM_COMPLETE"))
    assert not r["full_nonlinear_solution"] and r["cubic_first_only"]
    assert max(r["final_rate_changes"]) < 1.e-4
    for trial in r["scan"]:
        assert max(trial["checks"].values()) < 1.e-6
        assert len(trial["sectors"]) == 5
        assert all(0 < g < 1 for g in trial["timing"]["samples"][1]["growth_ratio"])
        assert trial["timing"]["relative_correction_at_boundary_zero"] > 1
    assert r["scan"][-1]["dipole_size"] < r["previous_dipole_size"]*1.e-4
