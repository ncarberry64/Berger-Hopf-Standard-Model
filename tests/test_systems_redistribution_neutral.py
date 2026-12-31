"""Independent neutral charge trace, spatial oscillators and transfer guards."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import redistribution_neutral as study
from bhsm.systems.parent_excited import SPIN


BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"


def records():
    return [json.loads((BASE/(name+".json")).read_bytes()) for name in
            ("cycle", "recovery", "restoration", "induction", "parent_response", "finite_surface")]


def test_massive_legs_generate_difference_source():
    X, Y, Z = SPIN
    eye = np.eye(2)
    k = np.array([1.5, 2.5])
    mu = float(records()[3]["mu0"])
    E = np.hypot(k, mu)
    s = -mu/30
    p = (1+s)/2
    rest = np.array([np.sqrt((1+mu/E)/2), -np.sqrt((1-mu/E)/2)]).T
    x = np.dot([p, 1-p], k/E)
    d = np.sqrt(1-s*s)*np.dot(*rest)
    omega = E[1]-E[0]
    Q3, QY = (X-eye)/4, -(3*eye+X)/4
    neutral = (5*Q3-3*QY)/8
    C = np.kron(1j*Y, -1j*Y)
    for tau in (0., .37, .8):
        w, a, b, c = np.array([2., -3., 5., 7.])/np.sqrt(87)
        T = 1j*Z@(w*eye+1j*(a*X+b*Y+c*Z))
        low, high = [np.sqrt(weight)*np.exp(-1j*e*tau)*np.kron(r[:, None], spatial)
                     for weight, r, e, spatial in zip((p, 1-p), rest, E, (eye, T))]
        occ, holes = low+high, C@(low-high).conj()
        density = occ@occ.conj().T-holes@holes.conj().T
        trace = lambda op: np.trace(density@op).real
        assert trace(np.kron(neutral, eye)) == pytest.approx(-x-d*np.cos(omega*tau)*c/2)
        j = [trace(np.kron(neutral@X, spin)) for spin in SPIN]
        np.testing.assert_allclose(j, -d*omega*np.sin(omega*tau)*np.array([b, -a, w])/2,
                                   atol=1.e-14)
        assert abs(trace(np.kron(Y, eye))) < 1.e-14
    # The torque pays for the nonconservation of the fermionic part alone.
    np.testing.assert_allclose(1j*(Z@neutral-neutral@Z), -Y/2)


@pytest.mark.parametrize("eps", [0., -.033, .033])
def test_first_order_vector_system_and_gauss(eps):
    W = float(records()[1]["results"]["scalar"]["W_over_R0"])
    k = 1/(2*np.pi**2*(6*10/16))
    def coeff(t):
        r = 1+eps*np.sin(np.pi*t)**2
        return k*W*r*r/4, eps*np.pi*np.sin(2*np.pi*t)/r
    # d=omega=x=1. Integrate the first-order vector system. The actual
    # longitudinal initial displacement remains present in the heavy mode.
    def rhs(t, u):
        mean, phi, l, n, Dg, Dh, Bh = u
        m2, h = coeff(t)
        return [-2*h*mean, 3*l-2*h*phi, -Dg-phi, -Dh,
                k*np.sin(t)/6+m2*l, -3*Bh+k*np.sin(t)/2+m2*n, 3*Dh]
    ts = np.linspace(0., .8, 241)
    initial = [-4/W, 0., 0., 0., -k/6, 0., 0.]
    sol = solve_ivp(rhs, [0., .8], initial, method="DOP853", t_eval=ts,
                    rtol=1.e-12, atol=1.e-16)
    assert sol.success
    mean, phi, l, n, Dg, Dh, Bh = sol.y
    m2 = coeff(ts)[0]
    np.testing.assert_allclose(m2*mean, -k, atol=1.e-14)
    np.testing.assert_allclose(-3*Dg+m2*phi, k*np.cos(ts)/2, atol=1.e-13)
    np.testing.assert_allclose(Bh, -3*n, atol=1.e-14)
    mean_bound, harmonic = study.driven()
    assert np.max(abs(mean)) <= float(mean_bound)+1.e-15
    spatial = np.sqrt(.75*l*l+2*n*n/3)
    assert 4.e-5 < np.max(abs(l)) < 5.e-5
    assert np.max(1.05*np.sqrt(5)*(abs(phi)/2+spatial)) < float(harmonic)
    if eps == 0:
        freq = np.sqrt(3+m2)
        exact = k*(np.cos(ts)-np.cos(freq*ts))/(2*(freq**2-1))
        np.testing.assert_allclose(exact, phi, atol=1.e-14)


def test_rank_forcing_and_launch_guards():
    args = records()
    row = study.audit(*args)
    assert row["upper_block_rank_loss_with_neutral_feedback"]
    assert not row["physical_prediction"] and not row["responding_parent_geometry_solved"]
    assert study.feedback(*study.driven()) < Q(row["rank_proof_forcing_allowance"])
    with pytest.raises(ValueError):
        study.feedback(Q(0), Q(".001"))
    args[1]["results"]["scalar"]["W_over_R0"] = "1000"
    with pytest.raises(ValueError):
        study.audit(*args)
    args = records()
    args[0]["results"]["rank"]["Dirac_budget"] = "0.00001"
    with pytest.raises(ValueError):
        study.audit(*args)
