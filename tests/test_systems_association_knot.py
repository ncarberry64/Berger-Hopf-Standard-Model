"""Checks on the axial finite-snapshot association estimates."""
import json

import numpy as np
import pytest

from bhsm.systems import association_knot as ak, association_mode, electron_knot as knot
from scripts import bhsm_reciprocal_flow as prior


def test_grid_bound_includes_unsampled_maximum():
    # The maxima of both modes occur at endpoints missing from the grid.
    n = 173
    r = (np.arange(n)+.5)*np.pi/(2*n)
    samples = np.stack([np.cos(2*r), 2j*np.cos(72*r)], axis=1)
    bound = ak.sampled_upper(samples, 72)
    assert np.max(np.linalg.norm(samples, axis=1)) < np.sqrt(5.) <= bound < 2.4
    with pytest.raises(ValueError, match="resolve"):
        ak.sampled_upper(samples[:5], 72)


@pytest.fixture(scope="module")
def axial():
    raw = prior.inputs()
    raw["reciprocal_flow"] = json.loads((prior.ROOT/prior.OUTPUT).read_bytes())
    orders = (18, 24, 42, 56)
    run = association_mode.build(raw, 2, 16, orders)
    sol, _ = association_mode.quadratic(run, orders)
    return run, sol


def test_mean_phase_does_not_change_the_charge_to_second_order(axial):
    run, sol = axial
    field = sol[ak.df.O].field
    saved = np.stack([column.rows.copy() for column in field.ket])
    phases, reduced = ak.remove_phase(run.bg, field)
    u, v = [c.rows for c in run.bg.ket]
    p, q = [c.rows for c in reduced.ket]

    def dot(x, y):
        return np.sum(x.conj()*y, axis=(1, 2))

    assert np.array_equal(saved, np.stack([column.rows for column in field.ket]))
    for base, raw, changed in zip((u, v), saved, (p, q), strict=True):
        assert abs((run.bg.w@dot(base, changed)).imag) < 1.e-9
        assert max(abs((dot(base, raw)-dot(base, changed)).real)) < 1.e-9
    delta = 2*(dot(saved[0]-p, v[..., ::-1])+dot(u, (saved[1]-q)[..., ::-1]))
    ref = knot.texture(u, v)
    expected = 1j*(phases[1]-phases[0])*(ref[:, 0]+1j*ref[:, 1])
    np.testing.assert_allclose(delta, expected, atol=2.e-10, rtol=1.e-12)


def test_nonvanishing_signed_zero_and_flux(axial):
    run, sol = axial
    info = ak.measure(run, sol)
    assert info["all_positive"] and info["hopf_abs"] == 25
    assert .001 < info["amplitude_safe"] < .002
    assert .02 < info["phase_reduced"]["amplitude_safe"] < .04
    assert max(abs(info["phase_coefficients"])) > 20000
    assert info["checks"]["normalized_error"] < 1.e-9
    assert info["margins"]["minus_D_dot_charge_gradient_lower"] > 0
    assert not info["physical_seed_identified"]
    with pytest.raises(ValueError, match="quadratic sectors"):
        ak.measure(run, {ak.df.O: sol[ak.df.O]})

    # Direct values away from the field bound's 1024-point midpoint grid.
    a = info["amplitude_test"]
    for azimuth in (.0, .431, 1.22, 3.84):
        pair = np.zeros((2, len(run.bg.y), 2, 2), complex)
        for order, waves in enumerate(ak.layers(run, sol)):
            for (m, _), field in waves.items():
                pair += a**order*np.exp(1j*m*azimuth)*np.stack([t.rows for t in field.ket])
        tex = knot.texture(*pair)
        assert min(np.linalg.norm(tex, axis=1)) >= info["margins"]["texture_norm_lower"]
        assert np.count_nonzero(np.diff(np.sign(tex[:, 2]))) == 1
        edge = np.flatnonzero(np.diff(np.sign(tex[:, 2])))[0]
        assert .44 < run.bg.y[edge] <= run.bg.y[edge+1] < .56
