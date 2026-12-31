"""Physical constraints, both axes, and recovery checks in the common angular evolution."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import coupled_response as cp
from bhsm.systems.coupled_exchange import compare, parity


def record(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def example():
    a, st = cp.fp.ec.build(record("electron"), record("circulation"))
    r = cp.Response(a, st, (12, 19, 45, 8, 44, 8))
    x = r.initial(record("evolving_flow")["results"]["phase"]["refined"])
    z, modes, coeff = r.modes(x)
    return r, x, z, modes, coeff


def test_unforced_initial_geometry_and_field(example):
    r, x, _, _, _ = example
    d = r.d
    assert np.count_nonzero(x[d.n:d.s]) == 0
    assert np.count_nonzero(x[d.q]) == 0
    assert np.linalg.norm(r.lapse@x) > 1.e-6
    assert max(r.checks.values()) < 1.e-8
    assert np.linalg.norm(r.constraints@x) < 1.e-11
    assert np.linalg.norm(r.beta@x) < 1.e-12
    assert len(r.beta) == 16
    # The tensor starts at zero with no prescribed velocity.
    speed = (r.generator@x)[d.q]
    assert max(abs(speed)) < 1.e-11
    force = (r.generator@r.generator@x)[d.q]
    assert min(np.linalg.norm(u) for u in np.split(force, 2)) > 1.e-4


def test_electric_and_magnetic_motion_on_both_axes(example):
    r, x, z, modes, coeff = example
    d = r.d
    assert max(compare(r.p.mode, r.state).values()) < 1.e-9
    sign = parity(d)
    t = .79
    first = modes@(coeff*np.exp(-1j*z*t))
    # Direct projected propagation of the exchanged sector. Use a different longitude.
    s = sign[:d.r]
    other = -(s[:, None]*r.generator)*s
    theta = .37
    second = expm(-1j*other*t)@(np.exp(1j*theta)*s*x)
    np.testing.assert_allclose(second, np.exp(1j*theta)*s*first[:d.r].conj(), atol=1.e-10, rtol=0.)
    for vector in (first, second):
        for field in np.split(vector[d.n:d.c], 4):
            assert np.linalg.norm(field) > 1.e-7


def test_launch_coefficient_and_cancellation(example):
    r, x, z, modes, coeff = example
    grad = record("joint_equilibrium")["results"]["marker"]["charge_y_derivative"]
    i = np.argmax(z.imag)
    obs = r.observable(grad).sum(axis=0)
    predicted = (obs@modes[:, i])*coeff[i]
    direct = r.contour(x, z[i], obs, radius=7.e-5, order=10)
    assert 1.e-7 < abs(predicted) < 1.e-6
    assert abs(predicted-direct) < 1.e-11
    sectors = r.angular(modes[:, i:i+1])[:, 0]
    assert abs(sum(sectors)) < 1.e-9
    assert sectors[0]*sectors[2] < 0


def test_retained_pencil_and_omitted_equation(example):
    r, _, z, v, _ = example
    d = r.d
    i = np.argmax(z.imag)
    assert np.max(abs((d.h-z[i]*d.g)@v[:, i])) < 1.e-9
    assert r.checks["omitted_scale"] < 1.e-9
    assert r.checks["stress"] < 1.e-9
    assert d.pairs == 8 and d.m == 13


def test_transfer_matches_direct_angular_derivatives(example):
    r, _, freq, modes, _ = example
    d = r.d
    i = np.argmax(freq.imag)
    v = modes[:, i]/np.linalg.norm(modes[:d.n, i])
    result = r.transfer(v, freq[i].imag)
    flux = result["half_angular_rate"]
    w = r.generator@v[:d.r]
    tangent = np.r_[-1j*w, np.zeros(len(v)-d.r)]
    step = .001
    plus, minus = r.angular(np.column_stack((v+step*tangent, v-step*tangent))).T
    np.testing.assert_allclose(flux.sum(axis=1), (plus-minus)/(4*step), atol=1.e-10, rtol=0.)
    assert np.max(abs(flux+flux.T)) < 1.e-11
    assert flux[0, 2] == 0.
    assert flux[0, 3] < 0 < flux[2, 3]
    np.testing.assert_allclose(result["via_geometry"].sum(axis=1), flux[:3, 3], atol=1.e-12)


def test_resume_from_four_geometry_profiles_without_diagonalizing():
    row = record("coupled_response")["results"]["scan"][-1]
    a, st = cp.fp.ec.build(record("electron"), record("circulation"))
    response = cp.Response(a, st, row["orders"])
    z, column = cp.restore_leading(response, row)
    d = response.d
    assert np.linalg.norm(d.h@column-z*(d.g@column)) < 1.e-8*np.linalg.norm(column)
    gradient = record("joint_equilibrium")["results"]["marker"]["charge_y_derivative"]
    b = response.observable(gradient).sum(axis=0)@column
    assert abs(b-complex(*row["leading"]["residue"])) < 1.e-14
    assert np.linalg.norm(response.constraints@column[:d.r]) < 1.e-10


def test_record_keeps_the_recovery_limits():
    saved = record("coupled_response")
    assert saved["turns"] == 1432 and saved["additional_trips"] == 0
    assert not any(saved[k] for k in ("physical_prediction", "stability_proved", "encapsulation_proved",
                                     "full_gravity_solved", "FULL_BHSM_COMPLETE"))
    data = saved["results"]
    assert not data["all_rates_converged"] and not data["formation_derived"]
    assert max(data["changes"][-1].values()) < 1.e-8
    for row in data["scan"]:
        assert row["end"]["circle"] < .002*row["peak"]["circle"]
        assert row["end"]["sky_density"] > .75*row["peak"]["sky_density"]
        assert row["leading"]["growth"] > .001
        assert max(row["checks"].values()) < 1.e-8
    row = data["scan"][-1]
    assert abs(row["both"]["joint_end"]-row["end"]["circle"]) < 1.e-12
    assert row["both"]["phi_frequency"] < 0 < row["both"]["psi_frequency"]
    assert abs(complex(*row["leading"]["residue"])-complex(*row["contour"])) < 1.e-11
    assert len(row["profile"]["tensor"]) == 32
