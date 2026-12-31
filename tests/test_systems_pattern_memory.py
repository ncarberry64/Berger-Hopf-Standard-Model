"""Full reflected shear histories and their two constant age coefficients."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad_vec

from bhsm.systems import pattern_memory as pm
from bhsm.systems.recirc_loop import T


@pytest.fixture(scope="module")
def saved():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return [json.loads((folder/(k+".json")).read_bytes())
            for k in ("electron", "moving_response_history")]


def test_unforced_and_pulsed_are_separate(saved):
    audit = pm.audit(*saved)
    for row in audit["cases"].values():
        assert row["archive_error"] < 1.e-13
        assert max(abs(np.asarray(row["continuity_defect"]))) > 2.e-5
        assert max(abs(np.asarray(row["magnetic_middle_shear"]))) > 1.e-6
        assert max(row["corrected_constant_peak"]) > 5.e-6
    with pytest.raises(ValueError):
        pm.audit(saved[0], dict(saved[1], turns=1157))


def by_characteristics(waves, age, history, q):
    """Direct transport of ell with no incoming difference and zero initial strain."""
    def k(r):
        return (waves.rotation(r)@waves.k)[:, [1, 3]]

    ray = np.zeros(waves.n)
    for a, derivative in history:
        def drive(s):
            return k(age+s)@derivative(s)
        ray = q*(ray+quad_vec(drive, 0., T-age)[0])+quad_vec(drive, T-age, T)[0]
    return ray-k(age)@a(T)


def test_constant_rows_and_velocity_obstruction(saved):
    waves = pm.Waves(pm.model(saved[0], 0.).layer)
    q = .5
    # Smooth strain, zero initial and final displacement with unequal velocities.
    omega = 1/6
    mode = np.array([.31, -.75])
    histories = [(lambda s, a=j*T: mode*np.sin(omega*(s+a)),
                  lambda s, a=j*T: mode*omega*np.cos(omega*(s+a))) for j in range(3)]
    for age in (.05, 1.3, 5.7):
        result = by_characteristics(waves, age, histories, q)
        f = pm.folded([[a(T-age)] for a, _ in histories], q)[0]
        np.testing.assert_allclose(result[[1, 7]], -(1-q)*f, atol=1.e-11)
    ends = pm.folded([[v(0.), v(T)] for _, v in histories], q)
    np.testing.assert_allclose(ends[1]-q*ends[0], -(1+q**3)*omega*mode, atol=1.e-12)
    with pytest.raises(ValueError):
        pm.folded(np.zeros((2, 4, 2)), 1.)


def test_whole_shear_resets_under_inverted_strain(saved):
    waves = pm.Waves(pm.model(saved[0], 0.).layer)
    q = .5
    a = lambda s: np.array([1.-np.cos(s), 1.-np.cos(2*s)])
    v = lambda s: np.array([np.sin(s), 2*np.sin(2*s)])
    history = [(a, v), (lambda s: -q*a(s), lambda s: -q*v(s))]
    for age in (.11, 2.3, 4.7):
        assert np.linalg.norm(by_characteristics(waves, age, history[:1], q)) > .1
        np.testing.assert_allclose(by_characteristics(waves, age, history, q),
                                   np.zeros(waves.n), atol=1.e-11)
