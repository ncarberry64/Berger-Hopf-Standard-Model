"""Transmitting pressure and angular modes from the saved motion, with no replay."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import sustain_limit as sl


@pytest.fixture(scope="module")
def saved():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    electron = json.loads((folder/"electron.json").read_bytes())
    start = json.loads((folder/"parent_patterns_history.json").read_bytes())
    base = start["trials"]["e"]
    layer = sl.model(electron, base["model"]["mu"]).layer
    return electron, start, base, layer, sl.sectors(layer)


def test_angular_generator_and_energy(saved):
    _, start, base, layer, systems = saved
    state = np.subtract(start["comparisons"]["total_plus"]["state"], base["state"])
    w, drive, project = systems["angular"]
    loop = layer.loop
    b = sl.parts(layer, state)[1]
    j = np.linspace(-1., 1., 7)
    shift = loop.a*(loop.k.T@b-j/layer.unit)
    velocity = np.zeros_like(state)
    sl.parts(layer, velocity)[1][:] = -loop.rot@(b+loop.bulk@loop.k@shift)
    np.testing.assert_allclose(project(velocity), 1j*w*project(state)+drive@j, atol=1.e-13)
    expected = b@np.linalg.pinv(loop.bulk)@b+loop.a@(loop.k.T@b)**2
    np.testing.assert_allclose(np.linalg.norm(project(state))**2, expected, rtol=1.e-10)
    # Every retained orbit mean must agree before the mobile-mode test applies.
    b[0] += 1.e-5
    with pytest.raises(ValueError, match="orbit means"):
        project(state)


def test_current_source_includes_gauss_correction(saved):
    _, start, base, layer, _ = saved
    states = np.array([v["state"] for v in [base, *start["comparisons"].values()]])
    x, y, p, _ = layer.r.unpack(states.T)
    rho, _, angular = zip(*(layer.sources(z) for z in states), strict=True)
    a = dict(column=(x+1j*y).T, potential=p.T, charge=np.array(rho))
    np.testing.assert_allclose(sl.source(layer, a), np.array(angular), atol=1.e-11)


@pytest.mark.parametrize("sector", ["diagonal", "angular"])
def test_real_joint_gram_and_exact_cancelling_profile(saved, sector):
    _, start, base, _, systems = saved
    w, drive, project = systems[sector]
    z = project(np.subtract(start["comparisons"]["ray_minus"]["state"], base["state"]))
    h = sl.T
    t = np.arange(769)*h/768
    matrix = sl.gram(w, drive, h)
    dual = np.linalg.solve(matrix, -np.r_[z.real, z.imag])
    kernel = np.exp(-1j*t[:, None, None]*w[None, :, None])*drive
    samples = np.einsum("tij,i->tj", np.concatenate((kernel.real, kernel.imag), axis=1), dual)
    result = sl.inspect(w, drive, z, 0*z, samples, h)
    assert result["endpoint_error"] < 1.e-12*np.linalg.norm(z)
    assert result["coherent_share"] == pytest.approx(1., abs=1.e-6)
    assert result["observed_rms"] == pytest.approx(result["start_rms_floor"], rel=1.e-6)
    assert result["norm"] == result["ratio"] == result["future_area_floor"] == 0.


def test_actual_1174_targets_no_evolution(saved):
    electron, start, *_ = saved
    report = sl.audit(electron, start)
    assert not report["encapsulation_proved"] and not report["physical_prediction"]
    assert len(report["frequencies"]["angular"]) == 28
    assert len(report["frequencies"]["diagonal"]) == 4
    for name, row in report["cases"].items():
        assert 2.e-7 < row["angular"]["norm"] < 2.4e-7
        if name.startswith("total"):
            assert 2.1e-5 < row["diagonal"]["future_rms_floor"] < 2.3e-5
        else:
            assert 5.e-5 < row["diagonal"]["future_rms_floor"] < 5.2e-5
