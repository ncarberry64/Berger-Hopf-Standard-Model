"""Independent checks of state sensitivity on the two real scalar probes."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import block_diag, expm

from bhsm.systems import channel_covariance as cc
from bhsm.systems.lepton_optical import scales


@pytest.fixture(scope="module")
def inputs():
    def load(name):
        file = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
        return json.loads(file.read_bytes())

    e = load("electron")
    op = load("operation_muon_family_pauli_20261215")
    saved = load("encapsulation_history")["trials"]
    return e, op["family"], saved["e"], scales(e, op)["tau"]


def test_saved_cut_and_reproducibility(inputs):
    result = cc.audit(*inputs)
    assert result["turn"] == 1154
    assert result["signed_spatial_trace"] == pytest.approx(13.98715471309, abs=1.e-9)
    matrix = np.array(result["delay_quadratic"])
    assert matrix[0, 0] == 0 and matrix[0, 1] == pytest.approx(9.4278000128, abs=1.e-9)
    assert np.linalg.det(matrix) < 0
    assert not result["covariance_selected"] and not result["physical_prediction"]
    assert json.loads(json.dumps(result, allow_nan=False)) == cc.audit(*inputs)


def test_wrong_geometry_or_history_rejected(inputs):
    e, family, restart, x = inputs
    with pytest.raises(ValueError, match="slot order"):
        cc.audit(e, dict(family, slots=family["slots"][::-1]), restart, x)
    with pytest.raises(ValueError, match="original electron"):
        cc.audit(e, family, restart, 2*x)
    with pytest.raises(ValueError, match="trip 1154"):
        cc.audit(e, family, dict(restart, turns=1152), x)


def test_pure_solutions_and_conjugate_charge_sector(inputs):
    t, r, area = cc.weights(inputs[1])
    np.testing.assert_allclose([sum(r), t@r, (t*t)@r, (t**3)@r],
                               [0., 0., area, area*t.sum()], atol=1.e-15)
    swap = np.kron(cc.X, np.eye(2))
    charge = np.kron(cc.Z, np.eye(2))
    for coeff in r:
        for s in (1, -1):
            plus, minus = cc.occupied(coeff, s)
            np.testing.assert_allclose(plus-minus, coeff*s*cc.Y)
            for n in (plus, minus):
                # The repository uses C=I-N and Gamma=swap followed by conjugation.
                c = block_diag(np.eye(2)-n, n.conj())
                np.testing.assert_allclose(c@c, c, atol=1.e-15)
                np.testing.assert_allclose(c+swap@c.conj()@swap, np.eye(4), atol=1.e-15)
                np.testing.assert_allclose(cc.comm(c, charge), 0, atol=1.e-15)
                np.testing.assert_allclose(np.linalg.eigvalsh(c), [0, 0, 1, 1], atol=1.e-15)


def test_noncommuting_fields_and_arbitrary_velocity(inputs):
    t, r, area = cc.weights(inputs[1])
    v, d, l = 2*cc.X, cc.Z+.1*cc.Y, cc.Z
    assert np.linalg.norm(cc.comm(v, d)) > 1
    x = .31
    jet = 8*x*np.trace(d@l).real*area*np.array([[0., 1.], [1., t.sum()]])
    for rate in (None, cc.X+7*cc.Z, 3*cc.Y):
        first, second = cc.direct(v, d, l, t, r, x, rate)
        np.testing.assert_allclose(first, 0, atol=1.e-12)
        np.testing.assert_allclose(second, jet, atol=1.e-12)


def test_delay_coefficient_against_evolution_of_the_two_states(inputs):
    t, r, _ = cc.weights(inputs[1])
    v, d, l = cc.X, cc.Z+.23*cc.X, cc.Z
    x = .9
    probe = np.kron(cc.X, np.eye(2))
    step = .0001
    contrast = np.zeros((2, 2), dtype=complex)
    for f, coeff in zip(t, r):
        h = np.kron(np.eye(2), v)+np.kron(cc.Z, d)+x*f*probe
        u = expm(-1j*h*step)
        b = u.conj().T@probe@u
        for sign in (1, -1):
            proj = (np.eye(2)+sign*l)/2
            plus, minus = cc.occupied(coeff, sign)
            value = -1j*np.trace(np.kron(plus-minus, proj)@(b@probe-probe@b))
            contrast += value*np.outer([1., f], [1., f])
    analytic = cc.direct(v, d, l, t, r, x)[1]
    np.testing.assert_allclose(contrast/step**2, analytic, atol=1.e-7, rtol=1.e-7)


def test_hidden_contrast_survives_induced_fields(inputs):
    """Direct tangent evolution of a synthetic feedback example with three spatial modes."""
    from scipy.integrate import solve_ivp

    t, r, area = cc.weights(inputs[1])
    x = .9
    signed = np.diag([1., -1., 0.])
    spatial = np.diag([0., 0., 1.])
    probe = np.kron(cc.X, np.eye(3))
    v = np.array([[.2, .4, .1], [.4, -.3, .1], [.1, .1, .7]])
    d = np.diag([1., -.7, .5])+.12*v
    h = np.kron(np.eye(2), v)+np.kron(cc.Z, d)
    load = np.kron(cc.Z, np.diag([1., .3, .8])+.2*v)
    assert np.linalg.norm(cc.comm(load, h)) > .01
    base = h+x*t[:, None, None]*probe
    weights = np.array([np.ones(3), t])
    step = .0002
    times = step*np.arange(1, 4)

    def run(sign, drive, feedback):
        # A third, identically occupied column ensures a nonzero instantaneous
        # change in the diagonal field under the scalar rotation.
        n = np.array([sum(np.kron(cc.occupied(ri, s)[sign], np.diag(np.diag(signed) == s))
                          for s in (1, -1)) + np.kron((np.eye(2)+cc.Y)/2, spatial)
                      for ri in r])
        k = -1j*weights[drive, :, None, None]*cc.comm(probe, n)

        def induced(z):
            scalars = weights@np.trace(probe@z, axis1=1, axis2=2)
            diag = np.trace(load@z.sum(axis=0))*load
            return feedback*(diag+.25*(scalars@weights)[:, None, None]*probe)

        if feedback:
            assert np.linalg.norm(induced(k)) > 1.

        def velocity(_, state):
            p, q = state.reshape(2, 3, 6, 6)
            op = base+induced(p-n)
            return -1j*np.stack((cc.comm(op, p), cc.comm(op, q)+cc.comm(induced(q), p))).ravel()

        sol = solve_ivp(velocity, [0., times[-1]], np.stack((n, k)).ravel(),
                        t_eval=times, method="DOP853", rtol=1.e-12, atol=1.e-14)
        assert sol.success
        tangent = sol.y.T.reshape(3, 2, 3, 6, 6)[:, 1]
        return np.trace(probe@tangent, axis1=-2, axis2=-1).real@weights.T

    expected = 8*x*area*np.trace(d@signed)*np.array([[0., 1.], [1., t.sum()]])
    for drive in range(2):
        plus, minus = (run(s, drive, .6) for s in (0, 1))
        assert np.linalg.norm(plus-run(0, drive, 0.)) > 1.e-4
        estimate = np.array([3., -3., 1.])@((plus-minus)/times[:, None]**2)
        np.testing.assert_allclose(estimate, expected[:, drive], atol=2.e-6)
