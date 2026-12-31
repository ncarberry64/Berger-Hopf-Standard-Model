"""Independent sign and conservation checks for local optical transfer."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import grounding_local as local


@pytest.fixture(scope="module")
def saved():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def read(name):
        return json.loads((root/(name+".json")).read_bytes())

    return local.audit(read("electron"), read("particle_identity_history"), read("forward_pressure"))


def test_uniform_parallel_wave_without_charge():
    # At this instant D=-2K, B=2K, E=-3K, curl B=4K, D'=-K.
    # All powers are constant in space and the energy flux vanishes.
    z = np.zeros(1)
    one = np.ones(1)/np.sqrt(2)
    state = dict(p=one, v=2*one, dp=3*one, dv=one, curl2=4*one, current=5*one,
                 coupling=1., rho=z, q=z, j=z, field=np.array([2., -2.]))
    a, speed = .72, -.2
    row = local.balance(state, a, speed, 48)
    assert abs(row["fixed_out"]) < 1.e-14
    assert abs(row["parallel_work"]+15*(1-a)) < 1.e-13
    assert abs(row["other_work"]) < 1.e-13
    assert abs(row["rate_correction"]+(1-a)) < 1.e-13
    assert abs(row["rate"]-14*(1-a)-8*np.sqrt(a*(1-a))*speed) < 1.e-13
    assert row["balance_error"] < 1.e-12


def test_moving_balances_and_signs(saved):
    json.dumps(saved, allow_nan=False)
    assert saved["parallel_refinement"] < 1.e-11
    assert saved["balance_error"] < 1.e-11
    for case in saved["cases"].values():
        inner, middle, outer = case["occupations"]
        assert inner["net_out"] < 0 < middle["net_out"] < outer["net_out"]
        assert outer["rate"] < 0 < middle["rate"] < inner["rate"]
        for r in case["occupations"]+case["stationary"]:
            assert r["parallel_work"] < 0 and r["fixed_out"] > 0
            assert r["parallel_force"][0] == 0.
            assert abs(r["rate"]+r["net_out"]+r["work"]-r["rate_correction"]) < 1.e-12
            assert abs(r["work"]-r["reference_work"]-r["nonreference_work"]) < 1.e-12
            residual = (np.array(r["momentum_rate"])+r["momentum_out"]+r["parallel_force"]
                        +r["other_force"]-np.array(r["electric_correction"])+r["force_correction"])
            np.testing.assert_allclose(residual, [r["radial_geometry"], 0., 0.], atol=1.e-12)


def test_flux_is_distinct_from_enclosed_work(saved):
    r = saved["cases"]["e"]["occupations"][1]
    assert abs(r["fixed_out"]-.00159020291) < 1.e-10
    assert r["fixed_out"]-r["canonical_out"] > 3.e-6
    assert abs(r["parallel_work"]+.00180906365) < 1.e-10
    assert abs(r["rate"]-.00112453568) < 1.e-10
    assert r["parallel_force"][1] < 0 < r["parallel_force"][2]
    assert r["momentum_out"][0] > 0
