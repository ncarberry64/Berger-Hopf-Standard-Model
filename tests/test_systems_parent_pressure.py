"""Independent variations of the moving charged state and its regular response."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import expm

from bhsm.systems import parent_pressure as pp
from bhsm.systems import passage_modes as pm


def saved(name):
    root = Path(__file__).resolve().parents[1]
    return json.loads((root/f"artifacts/systems/{name}.json").read_bytes())


@pytest.fixture(scope="module")
def weak():
    return saved("weak")


@pytest.mark.parametrize("beta", [1.e-12, .026, 1., 11., 5.e5])
def test_all_residues_from_eigenvector_perturbation(beta):
    """Differentiate the normalized eigenvectors with a complete loaded basis."""
    order = 12
    d, b = pm.radial(order)
    q, w, _ = pm.modes(beta, order, order)
    dq, dw = pp._residue_slopes(d, b*b, q, w, beta)
    y = q*q
    gap = y[None, :]-y[:, None]
    np.fill_diagonal(gap, np.inf)
    projection = (3-y)*np.sqrt(w[:, None]*w)/gap
    np.fill_diagonal(projection, -.5*w)
    expected = 1+2*(np.sqrt(w)@projection)/np.sqrt(w)
    np.testing.assert_allclose(dw, expected, atol=1.e-8, rtol=1.e-8)
    total = beta*(b@b)
    assert w@dw == pytest.approx(total/(1+total)**2, abs=1.e-9)
    # Product of (q^2-3) is det(K-3M)/det(M), only det(M) varies.
    assert (2*q*dq/(y-3)).sum() == pytest.approx(-total/(1+total), abs=1.e-9)


def test_anchor_derivative_at_neumann_zero():
    d, b = pm.radial(16)
    omega = np.array([np.sqrt(d[0]), 3., 3.05])
    f, fy = pp._matching_slopes(d, b*b, omega)
    assert f[0] == pytest.approx(0., abs=1.e-14)
    assert fy[0] == pytest.approx(-1/b[0]**2, abs=1.e-13)
    delta = 1.e-5
    secant = (pm.cap_ratio(np.sqrt(omega**2+delta), 16)
              -pm.cap_ratio(np.sqrt(omega**2-delta), 16))/(2*delta)
    np.testing.assert_allclose(fy, secant, atol=1.e-9, rtol=0.)


@pytest.mark.parametrize("family,unit,a,s,keep,anchor", [
    ("tau", 1., 425., 1.12, 3, None),
    ("tau", .1, 594., .85, 1, 3.01),
    ("mu", .1, 9111., .97, 5, None),
    ("mu", 1., 8640., 1.2, 3, 1.),
])
def test_combined_variation_and_small_regular_response(weak, family, unit, a, s, keep, anchor):
    base = pm.Path.saved(weak, family, unit, keep=keep, anchor=anchor)
    path = replace(base, initial=s*base.initial)
    block = path.state(a)
    pi, force = pp.derivatives(path, a, block)
    np.testing.assert_array_equal(pi, pp.operators(path, a, block))
    np.testing.assert_array_equal(force, pp.scalar_force(path, a, block))
    energy = block.parts()
    np.testing.assert_allclose(pi[:2], (energy+force)[:2], atol=1.e-14)
    np.testing.assert_allclose(pi[2:4], (energy-2*force)[2:4], atol=1.e-14)

    # Change R and v simultaneously. Use target-poles directly so subtracting
    # the diagonal does not lose precision on tiny regular shifts.
    zrate, srate = .63, -.37

    def shifted(t):
        shifted_path = replace(path, initial=path.initial*np.exp(t*srate))
        b = shifted_path.state(a*np.exp(t*(zrate+srate)))
        parts = b.parts()
        parts[4, :b.n, :b.n] = (b.target-b.poles)/b.radius
        u = expm(-t*(zrate-.5*srate)*block.frame)
        return u.T@parts@u

    h = .002
    expected = (shifted(2*h)-8*shifted(h)+8*shifted(-h)-shifted(-2*h))/(12*h)
    op = zrate*pi+srate*force
    np.testing.assert_allclose(op, expected, atol=1.e-9, rtol=0.)
    n = block.n
    np.testing.assert_allclose(op[4, :n, :n], expected[4, :n, :n], atol=1.e-16, rtol=2.e-7)
    np.testing.assert_allclose(op[4, :n, n:], expected[4, :n, n:], atol=1.e-13, rtol=2.e-8)


def test_two_work_terms_and_internal_exchange_on_moving_state(weak):
    path = pm.Path.saved(weak, "tau", 1.)
    # No rate or work is fitted. The independent work integrals must recover
    # all five proper energies for a coherent state with changing R and scalar.
    def local(t):
        s = np.exp(-.16*t+.03*t*t)
        moving = replace(path, initial=path.initial*s)
        a = 380.*s*np.exp(.32*t-.12*t*t)
        return moving, a, moving.state(a), .32-.24*t, -.16+.06*t

    z0 = np.array([1., 1j, -1., .8, -.7+1j, .4])
    z0 /= np.linalg.norm(z0)
    n = len(z0)

    def rhs(t, y):
        moving, a, b, zr, sr = local(t)
        state = y[:n]
        pi, force = pp.derivatives(moving, a, b)
        dz = -1j*b.generator(zr-.5*sr)@state
        exchange = 2*((b.parts()@state.conj())@(-1j*b.h@state)).real
        return np.r_[dz, -zr*pp.values(pi, state), -sr*pp.values(force, state), exchange]

    sol = solve_ivp(rhs, (0., 1.4), np.r_[z0, np.zeros(15)], method="DOP853",
                    rtol=5.e-11, atol=2.e-13)
    assert sol.success
    end = sol.y[:, -1]
    actual = pp.values(local(1.4)[2].parts(), end[:n])-pp.values(local(0.)[2].parts(), z0)
    radial, scalar, transfer = end[n:].real.reshape(3, 5)
    assert abs(transfer.sum()) < 1.e-13
    assert abs(radial.sum()) > .1 and abs(scalar.sum()) > .01
    np.testing.assert_allclose(actual, radial+scalar+transfer, atol=5.e-10, rtol=0.)


def test_all_archived_states_and_corrupt_phase(weak):
    passage = saved("passage")
    record = pp.audit(weak, passage)
    json.dumps(record, allow_nan=False)
    assert record["saved_states_checked"] == 100 and record["distinct_path_points"] == 18
    assert record["max_abs_Pi_change_if_frame_omitted"] == pytest.approx(.010335831)
    tau = record["prescribed_no_pause_readings"]["tau_1"]
    assert tau["after_field"]["Pi"] > tau["launch"]["Pi"]
    assert tau["after_field"]["scalar_force"] > tau["launch"]["scalar_force"]
    assert not record["physical_prediction"]
    run = passage["results"]["cycle"]["runs"]["tau_1"]
    amplitude = run["no_pause_path"]["after_field"]["amplitudes"][3]
    amplitude[:] = [-float(x) for x in amplitude]
    with pytest.raises(ValueError, match="saved complex state"):
        pp.audit(weak, passage)
