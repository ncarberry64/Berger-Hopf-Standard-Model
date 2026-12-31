"""Checks of the coexact carrier, exact memory and missing-field calculation."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.linalg import expm

from bhsm.systems import pattern_action as pa
from bhsm.systems.circulation_moving import Linked


@pytest.fixture(scope="module")
def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return tuple(json.loads((folder/(name+".json")).read_bytes())
                 for name in ("electron", "moving_response_history"))


def test_global_basis_and_coexact_spectra(inputs):
    a = Linked(inputs[0], 5, order=8)
    t, degrees, h = pa.rotation(a)
    for k in degrees:
        check = a.p@t[k-1]/np.sqrt(2)
        np.testing.assert_allclose(check, pa.profile(a, int(k)), atol=1.e-10)
        np.testing.assert_allclose(np.linalg.eigvalsh(h[k-1:k+1, k-1:k+1]),
                                   [4*k*k, 4*(k+1)**2])
    np.testing.assert_allclose(np.diag(np.linalg.inv(h))[degrees-1], 1/(4*degrees*(degrees+1)))


def test_memory_with_nonzero_canonical_velocity_term(inputs):
    # Exact solution of a forced 4x4 first order system by an augmented exponential.
    h = pa.rotation(Linked(inputs[0], 5, order=8))[2][1:3, 1:3]
    affine = np.zeros((5, 5))
    affine[:2, 2:4], affine[2:4, :2] = np.eye(2), -h
    affine[:4, 4] = [.01, .5, .9, -.7]
    initial = np.array([.7, -.3, .2, .9, 1.])
    nu, t = np.sqrt(h[1, 1]), 1.27
    def state(time):
        return expm(time*affine)@initial

    def kernel(s):
        age = nu*(t-s)
        return (np.cos(age)*affine[1, 4]
                +np.sin(age)/nu*(affine[3, 4]-h[1, 0]*state(s)[0]))
    recovered = initial[1]*np.cos(nu*t)+initial[3]*np.sin(nu*t)/nu+quad(kernel, 0., t)[0]
    assert abs(recovered-state(t)[1]) < 1.e-11


def test_curl_error_against_full_least_squares(inputs):
    l = pa.model(inputs[0], inputs[1]["trials"]["e"]["model"]["mu"])
    basis = pa.rotation(l.layer.r.a)
    transform, k, _ = basis
    jet = pa.field_jet(l, inputs[1]["trials"]["e"])-pa.field_jet(l, inputs[1]["empty"]["e"])
    weight = np.sqrt(l.layer.r.omega2)
    table = weight[:, None]*transform[np.r_[0, k[:-1]-1]].T
    y = weight*jet[0]
    coeff = np.linalg.lstsq(table, y, rcond=None)[0]
    result = pa.project(jet, basis)
    assert np.linalg.norm(y-table@coeff)**2/(y@y) == pytest.approx(
        result["minimum_magnetic_error_fraction"], abs=1.e-11)
    with pytest.raises(ValueError, match="1158"):
        pa.field_jet(l, dict(inputs[1]["empty"]["e"], turns=1157))


def test_record_and_companion_effect(inputs):
    report = pa.audit(*inputs)
    assert not report["physical_prediction"]
    for k, target in zip(("e", "mu", "tau"), (.030020389, .031414583, .793726205), strict=True):
        case = report["cases"][k]
        assert case["difference"]["minimum_magnetic_error_fraction"] == pytest.approx(target, abs=1.e-8)
        for result in case.values():
            r = result["degree_two"]
            net = sum(r[q] for q in ("direct", "angular", "stress", "from_carrier", "from_companion"))
            assert net == pytest.approx(r["momentum_rate"], abs=1.e-12)
            assert abs(r["from_companion"]) > 1.e-8
    json.dumps(report, allow_nan=False)
