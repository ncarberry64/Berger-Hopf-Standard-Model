"""Independent checks of optical spatial multipliers and instantaneous rank."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm, null_space

from bhsm.systems import response_projection as rp


@pytest.fixture(scope="module")
def inputs():
    base = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def load(key):
        return json.loads((base/(key+".json")).read_bytes())

    return (load("electron"), load("operation_muon_family_pauli_20261215")["family"],
            load("charged_channels_history")["trials"])


@pytest.fixture(scope="module")
def spatial(inputs):
    layer = rp.model(inputs[0], inputs[2]["e"]["model"]["mu"]).layer
    return layer.r.a


def test_saved_local_multiplier_and_hopf_current(spatial):
    a = spatial
    zero = np.zeros_like(a.y)
    b = rp.vertex(a, 2)
    np.testing.assert_allclose(rp.vertex(a, 0), np.roll(np.eye(2*a.m), a.m, axis=0))
    h = np.sqrt(5)*(6*a.y**2-6*a.y+1.)
    np.testing.assert_allclose(rp.profile(a, 2), h, atol=1.e-14)
    np.testing.assert_allclose((a.matter(zero, zero, 1+h)-a.free)/a.mu, b, atol=1.e-12)
    np.testing.assert_allclose(a.free-a.matter(zero, zero+1.), rp.hopf(a), atol=1.e-11)
    with pytest.raises(ValueError, match="even degree"):
        rp.vertex(a, 1)


def test_project_before_or_after_multiplication(spatial):
    a = spatial
    rng = np.random.default_rng(765)
    c = rng.normal(size=2*a.m)+1j*rng.normal(size=2*a.m)
    c /= np.linalg.norm(c)
    for k in (0, 2, 24, 26):
        b = rp.vertex(a, k)
        # Explicitly reconstruct and integrate the discarded function.
        u, d = a.spin(c)
        f, g = a.spin(b@c)
        h = rp.profile(a, k)[:, None]
        residual = 0.
        for basis, original, compressed in ((a.u, u, f), (a.d, d, g)):
            remainder = h*(basis@original[:, ::-1])-basis@compressed
            residual += a.w@(abs(remainder)**2).sum(axis=1)
        out = rp.outside(a, k, c)
        assert residual == pytest.approx(out["missing"], abs=1.e-11)
        if k == 26:
            assert np.linalg.norm(b) < 1.e-10 and residual > .1
        if k == 0:
            assert residual < 1.e-20


def test_immediate_current_derivative_and_energy(inputs, spatial):
    a = spatial
    layer = rp.model(inputs[0], inputs[2]["tau"]["model"]["mu"]).layer
    c = np.concatenate(rp.rows(layer, np.array(inputs[2]["mu"]["state"])))
    ops = np.array([rp.vertex(a, k) for k in (0, 2, 4)])
    current = rp.hopf(a)
    s, dj = rp.readings(c, ops, current)
    for k, b, val, slope in zip((0, 2, 4), ops, s, dj, strict=True):
        # The existing source routine is a real quadratic, extended to complex columns.
        def measured(angle):
            p = expm(-1j*angle*b)@c
            return sum(2*a.w@(a.y*a.sources(x)[4]) for x in (p.real, p.imag))

        delta = .00001
        assert (measured(delta)-measured(-delta))/(2*delta) == pytest.approx(slope, abs=1.e-9)
        raw = sum(4*np.real((u[:, 0].conj()*u[:, 1])@(a.w*rp.profile(a, k)))
                  for u in (design@piece for design, piece in zip((a.u, a.d), a.spin(c))))
        assert raw == pytest.approx(val, abs=1.e-12)


def test_hidden_current_directions_and_guards(inputs):
    result = rp.audit(*inputs)
    assert result["spatial_rank"] == 13 and not result["physical_profile_selected"]
    assert [v["rank"] for v in result["both_channels_by_mode_count"].values()] == [2, 4, 6, 6]
    assert result["one_channel_six_modes"]["rank"] == 6
    # Reconstruct the null space by a separate solve, retaining all three controls.
    row = [result["readings"][k] for k in result["family_order"]]
    sx, jx = [np.array([np.kron([1., item["tree_weight"]], item[name]) for item in row])
              for name in ("source", "current_slope")]
    hidden = null_space(sx)
    assert hidden.shape == (26, 23)
    assert np.linalg.norm(sx@hidden) < 1.e-12
    assert np.linalg.matrix_rank(jx@hidden) == 3
    np.testing.assert_allclose(np.linalg.norm(jx@hidden, axis=1)/np.linalg.norm(jx, axis=1),
                               result["current_fraction_orthogonal_to_all_sources"])
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    e, family, trials = inputs
    with pytest.raises(ValueError, match="trip 1156"):
        rp.audit(e, family, dict(trials, e=dict(trials["e"], turns=1155)))
