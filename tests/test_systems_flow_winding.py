"""Independent checks of field projections and the finite-time winding result."""
from fractions import Fraction as Q
import json
from math import atan, pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems.flow_winding import audit, evolution, moments, sources
from bhsm.systems.knot_formation import degrees

DATA = Path(__file__).resolve().parents[1]/"artifacts/systems"
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
X, _, Z = PAULI
SPATIAL = np.kron(X, Z)
REST = np.kron(Z, np.eye(2))
G = 1/(16*pi*pi)
INITIAL = np.array([2/3, -2/3, -1j/3, 0, 1, 0, 0, 0, 0, 0, 0, 0])


def saved():
    return [json.loads((DATA/(name+".json")).read_bytes())
            for name in ("knot_response", "electron", "bubble")]


def frame(c, n, h):
    s = np.sqrt(1-c*c)
    axis = np.array([0., 0., 1.])
    rad = np.einsum("i,ijk->jk", n, PAULI)
    column = np.eye(2)[:, 0 if h > 0 else 1]
    basis = np.column_stack([(np.sqrt((1+c)/2)*np.eye(2)+p*1j*np.sqrt((1-c)/2)*rad)@column
                             for p in (1, -1)])
    vectors = [-s*n, axis+(c-1)*n[2]*n, c*axis+(1-c)*n[2]*n, s*np.cross(axis, n)]
    return np.kron(np.eye(2), basis), np.array(vectors)


@pytest.mark.parametrize("h", [1, -1])
def test_direct_dirac_density_and_current(h):
    rng = np.random.default_rng(26)
    for t in np.linspace(.02, 3.1, 12):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        leg = rng.normal(size=4)+1j*rng.normal(size=4)
        leg /= np.linalg.norm(leg)
        M, vectors = frame(np.cos(t), n, h)
        u, w = (M@leg).reshape(2, 2)
        C, D, *coeff = moments(leg, h)
        density = 1+C*np.cos(t)+D*np.sin(t)*n[2]
        assert np.vdot(M@leg, M@leg).real == pytest.approx(density)
        j = [2*np.vdot(u, s@w).real for s in PAULI]
        np.testing.assert_allclose(j, coeff@vectors, atol=1.e-14)


def test_field_matrices_by_spherical_quadrature():
    rng = np.random.default_rng(71)
    y = np.r_[rng.normal(size=8)+1j*rng.normal(size=8), .09, -.13, .01, .28]
    dy = evolution(y, .05, G)
    C, D, _, _, t0, t1 = sources(y)
    for offset, h in ((0, 1), (4, -1)):
        # c=+-1/2 matches the first three moments. The six directions
        # integrate every angular polynomial here up to degree three.
        V = np.zeros((4, 4), dtype=complex)
        for c in (-.5, .5):
            for n in np.vstack([np.eye(3), -np.eye(3)]):
                M, vectors = frame(c, n, h)
                scalar = G*(C*c+D*np.sqrt(1-c*c)*n[2])/6
                axis = y[8:10]@vectors[2:]
                coupling = np.kron(X, np.einsum("i,ijk->jk", axis, PAULI))
                V += M.conj().T@(scalar*np.eye(4)-coupling)@M/12
        leg = slice(offset, offset+4)
        np.testing.assert_allclose(1j*np.array(dy[leg]), (.05*REST+1.5*SPATIAL+V)@y[leg],
                                   atol=1.e-14)
    np.testing.assert_allclose(dy[10:], G*np.array([t0, t1])/2-4*y[8:10])


def test_electric_contact_and_projected_continuity_residual():
    mu = .0004
    dy = np.array(evolution(INITIAL, mu, G))
    C, _, J, K, _, _ = sources(INITIAL)
    # Full spatial derivative from the local potential is a phase and
    # drops out of the density. Compare projected coefficients against it.
    a = np.array(sources(INITIAL+dy))
    b = np.array(sources(INITIAL-dy))
    dC, dD, _, _, dT, dU = (a-b)/2
    assert dC == pytest.approx(3*J)
    assert dD-3*K == pytest.approx(20*G/243)
    assert dT == pytest.approx(8*mu/9)
    assert dU == pytest.approx(8*mu/9+8*G/243)
    assert C == pytest.approx(-8/9)
    record = audit(*saved())
    theta = np.linspace(0, pi/2, 10001)
    cap = 2*C/pi*np.sum(np.cos(theta)*np.sin(theta)**2)*theta[1]
    assert cap == pytest.approx(float(record["corrected_northern_charge_over_q"]))
    assert 2*cap == pytest.approx(float(record["archived_northern_charge_over_q"]))


def test_winding_bounds_against_loaded_trajectory():
    record = audit(*saved())
    assert json.loads(json.dumps(record, allow_nan=False)) == record
    mu = float(record["controls"]["mu"])
    run = solve_ivp(lambda t, y: evolution(y, mu, G), (0, 3), INITIAL, method="DOP853",
                    rtol=1.e-12, atol=1.e-14, dense_output=True)
    assert run.success
    for y in run.sol(np.linspace(0, 3, 81)).T:
        C, D, _, _, T, U = sources(y)
        a, b, da, db = y[8:].real
        energy = G*(C*C+D*D)/48+(da*da+db*db+4*(a*a+b*b))/(2*G)-(a*T+b*U)/2
        for leg, sign in ((y[:4], 1), (y[4:8], -1)):
            assert abs(np.vdot(leg, leg)-1) < 2.e-11
            energy += sign*np.vdot(leg, (mu*REST+1.5*SPATIAL)@leg).real
        assert energy == pytest.approx(-2*mu/9+G*(8/9)**2/48, abs=1.e-12)
        plus = np.linalg.norm(y[[0, 2]])
        minus = np.linalg.norm(y[[1, 3]])
        assert (plus-minus)**2 >= float(Q(record["occupied_density_times_volume_lower_bound"]))
    times = (pi/6, 2*atan(7)/3, pi/2, 5*pi/6)
    for t, window in zip(times, record["windows"], strict=True):
        for dt in (-.005, 0, .005):
            y = run.sol(t+dt)
            u, v, w, r = y[:4]
            assert degrees(u, -v)-degrees(w, -r) == window["relative_winding"]
            gap = min(abs(abs(u)**2-abs(v)**2), abs(abs(w)**2-abs(r)**2))
            assert gap >= float(Q(window["loaded_gap_abs_lower_bound"]))
            assert abs(sources(y)[0]) >= float(Q(window["absolute_charge_cosine_lower_bound"]))
    assert record["relative_winding_sequence"] == [-1, 0, 1, -1]
    assert record["minimum_additional_rest_column_zero_events"] == 4
    assert not record["raw_local_continuity_exact"] and not record["full_Dirac_Maxwell_solved"]


def test_different_launch_or_loading_rejected():
    prior, electron, bubble = saved()
    prior["results"]["formation"]["formation"]["upper_amplitude"] = "1/3"
    with pytest.raises(ValueError, match="crossing"):
        audit(prior, electron, bubble)
    prior, electron, bubble = saved()
    bubble["results"]["transport"]["mu"] = "1"
    with pytest.raises(ValueError, match="mass range"):
        audit(prior, electron, bubble)
