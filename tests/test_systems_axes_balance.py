"""Whole-surface energy, both rotation generators, and the two column norms."""
from hashlib import sha256
import json

import numpy as np
import pytest

from scripts import bhsm_axes_balance as driver
from bhsm.systems import axes_balance as ab


@pytest.fixture(scope="module")
def report():
    doc = json.loads(driver.TARGET.read_bytes())
    assert doc["checkpoint"] == driver.BASE and doc["degree"] == 2
    assert not any(doc[k] for k in ("physical_prediction", "FULL_BHSM_COMPLETE", "stability_proved"))
    for key, digest in doc["hashes"].items():
        p = driver.TARGET.with_name(key+".json")
        raw = p.read_bytes().replace(b"\r\n", b"\n")
        meta = json.loads(raw)
        assert digest == sha256(raw).hexdigest()
        assert sha256(p.with_suffix(".npz").read_bytes()).hexdigest() == meta.get("sha256", meta.get("npz_sha256"))
    return doc


def test_rigid_components_and_exchange():
    e, phi, psi = 2+1j, -.5+2j, 5-.1j
    f = ab.RIGID@np.array([e, -phi-psi, -phi+psi])
    np.testing.assert_allclose(f, [e, phi, psi])
    np.testing.assert_allclose(ab.exchange(f), [e.conjugate(), -psi.conjugate(), -phi.conjugate()])
    np.testing.assert_allclose(ab.exchange(ab.exchange(f)), f)


def test_launch_phases_and_interval_quadrature():
    # Compare each product in the positive-psi convention to direct time integration.
    z = np.array([1+.01j, -3+.02j, -1+.03j])
    a, b = np.exp(1j*ab.PHASE_A), np.exp(1j*ab.PHASE_B)*ab.RATIO_B
    clock = 1.3
    table = ab.weights(z, clock, a, b)
    x, w = np.polynomial.legendre.leggauss(64)
    for k, (coeff, freq) in enumerate(((a, z), (b, -z.conj()))):
        def mean(shift):
            q = coeff*np.exp(-1j*np.pi*(x[:, None]+1+shift)*freq/clock)
            return np.array([(1 if i == -j else 2)*w@(q[:, -i-1].conj()*q[:, j-1])/2
                             for i, j in ab.tr.BEATS])
        np.testing.assert_allclose(table["first"][:, k], mean(0), atol=2.e-14)
        np.testing.assert_allclose(table["change"][:, k], mean(2)-mean(0), atol=2.e-14)
    np.testing.assert_allclose(ab.weights(z, clock, a, a.conj())["end"][:, 1],
                               table["end"][:, 0].conj(), atol=1.e-15)


@pytest.mark.parametrize("n", ["16", "24"])
def test_direct_rows_and_earlier_control(report, n):
    row = report["results"][n]
    np.testing.assert_array_less(np.max(row["checks"], axis=0), [1.e-13, 1.e-13, 2.e-10, 2.e-14, 4.e-9])
    assert max(row["phase_check_weighted"]) < 2.e-17
    previous = json.loads(driver.TARGET.with_name("field_exchange.json").read_bytes())
    earlier = previous["results"][n]["sharp"]["regions"]["whole"]["by_degree"]["2"]
    control = row["cases"]["single"]["readings"]
    for t in ("first", "change"):
        target = np.array(earlier[t])[[0, 1, 2, 9]]
        np.testing.assert_allclose(np.array(control[t]["sectors"])[:, 1:], target, atol=2.e-17, rtol=0.)
    worst = np.argmax(np.array(row["raw_rows"])[:, 0])
    assert report["pairs"][worst] == [-2, 2]
    assert row["raw_rows"][worst][0] > 4.e-5


@pytest.mark.parametrize("n", ["16", "24"])
def test_two_rotations_and_independent_norms(report, n):
    row = report["results"][n]
    assert max(row["row_envelope"]["absolute"]) < 4.6e-13
    assert max(row["number_envelope"]["absolute"]) < 3.5e-14
    for case in row["cases"].values():
        assert max(map(abs, case["torus_error"])) < 1.e-18
        for t, read in case["readings"].items():
            np.testing.assert_allclose(np.sum(read["sectors"], axis=0), read["residual"], atol=2.e-17)
            np.testing.assert_allclose(np.sum(read["populations"], axis=0), read["number_defect"], atol=2.e-16)
            if t != "change":
                np.testing.assert_array_less(np.abs(read["residual"]), row["row_envelope"]["absolute"])
                np.testing.assert_array_less(np.abs(read["number_defect"]), row["number_envelope"]["absolute"])
    for t in ("launch", "first", "change", "end"):
        mirror = row["cases"]["mirror"]["readings"][t]
        control = row["cases"]["single"]["readings"][t]
        single = np.array(control["sectors"])
        np.testing.assert_allclose(mirror["sectors"], single+ab.exchange(single), atol=3.e-17, rtol=0.)
        assert abs(np.diff(mirror["number_defect"])[0]) < 1.e-18
    trial = row["cases"]["unequal"]["readings"]["change"]
    assert trial["sectors"][2][1] < -8.e-9 and trial["sectors"][2][2] > 4.e-9
    assert trial["sectors"][3][1] > 8.e-9 and trial["sectors"][3][2] < -4.e-9
    assert max(map(abs, trial["residual"])) < 8.e-16
