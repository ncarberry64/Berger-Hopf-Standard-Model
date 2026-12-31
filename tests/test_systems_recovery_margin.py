"""Cross-check the weighted energy and four-leg launch estimates independently."""
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import recovery_margin as rm


def records():
    directory = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((directory/f"{name}.json").read_bytes())
            for name in ("restoration", "induction", "parent_response", "finite_surface")]


def test_positive_integral_system_includes_all_feedback():
    limits = rm.budgets()
    W, M = .00004, .01
    def rhs(_, state):
        field, connection, error = state
        current = (1+3*W)*(10+20*error+12*error**2)
        return [9*M*field+current/300, (1+3*M)*field,
                (2.5+3*error)*(W+(1+3*W)*connection)]
    result = solve_ivp(rhs, (0, .025), [.009, 1.e-5, 0], rtol=1.e-12, atol=1.e-15)
    assert result.success
    field, connection, error = result.y[:, -1]
    assert .0098 < field < Q(limits["field_majorant"]) < .01
    assert .00024 < connection < .00027
    assert .000010 < error < Q(limits["spinor_majorant"]) < .000012
    with pytest.raises(ValueError, match="margin"):
        rm.budgets(T=Q(1, 30))
    with pytest.raises(ValueError, match="loss"):
        rm.budgets(M=Q(1, 8))


def test_nonconstant_metric_and_launch_displacement():
    restoration, induction, parent, finite = records()
    trial = rm.audit(restoration, induction, parent, finite)
    # Reconstruct from the stored linear Einstein scalar and angular
    # harmonics. A degree-two harmonic has gradient norm sqrt(8) times its norm.
    old = parent["results"]["antipodal"]
    a, b = np.abs(np.array(old["launch_conformal_coefficients_over_kappa_R_over_V"], float))
    r1, r2 = np.sqrt(5)*1.05, np.sqrt(14)*1.05**2
    gamma = 1/200000
    potential = gamma*(a+b*r2/4)
    derivative_sum = np.sqrt(3*8)*gamma*b*r2/4
    assert 4.5*potential+derivative_sum/2 < Q(trial["launch"]["linear_metric_Dirac_ceiling"])
    assert 3*gamma*(a+3*b*r2/4) < Q(trial["launch"]["linear_metric_Maxwell_ceiling"])
    lam = 1/(32*np.pi**2)
    field = r1*np.sqrt(2*lam*float(old["R_electric_energy_at_launch"]))
    assert .008 < field < .009
    with pytest.raises(ValueError, match="linear launch"):
        rm.launch_check(Q("0.00001"), Q("0.00004"), Q(".01"), Q(".009"))


def test_free_spinor_blocks_and_loaded_margins():
    inputs = records()
    mu = float(inputs[1]["mu0"])
    trial = rm.audit(*inputs)
    def rest(k):
        z = mu/np.hypot(k, mu)
        return np.array([np.sqrt((1+z)/2), -np.sqrt((1-z)/2)])
    def rhs(t, vals):
        low, high = vals.reshape(2, 2)
        mass = mu*(1+np.sin(np.pi*t)**2/128)
        return -1j*np.r_[np.diag([mass, -mass])@low-1.5*low[::-1],
                         np.diag([mass, -mass])@high-2.5*high[::-1]]
    states = solve_ivp(rhs, [0, .025], np.r_[rest(1.5), rest(2.5)]+0j,
                       rtol=1.e-12, atol=1.e-14, t_eval=np.linspace(0, .025, 21))
    assert states.success
    for s in (-mu/30, 0, mu/30):
        p = (1+s)/2
        low, high = states.y[:2], states.y[2:]
        # Folded cancellation angle minimizes each block over all of S^3.
        exact_gap = abs(np.sqrt(p)*abs(low)-np.sqrt(1-p)*abs(high))
        assert np.min(exact_gap)-np.sqrt(2)*.000012 > .010*mu
        dipole = np.sqrt(1-s*s)*np.sum(low.conj()*high, axis=0).real
        assert np.min(dipole)-.000012*20.1 > .974
    assert trial["duration_factor_vs_saved_interval"] == 50
    assert not trial["launch"]["future_bounds_on_responding_solution_verified"]
    assert not trial["physical_prediction"]


def test_analytic_loss_budget_at_high_degrees():
    # For each pair the weight quotient accounts for multiplication.
    # The curl multiplier grows with the *sum*, including coefficient degree.
    n = np.arange(3001, dtype=float)
    def weight(j):
        return np.sqrt((j+1)*(j+2)*(2*j+3)/6)
    for j in (0, 1, 2, 60, 800, 3000):
        quotient = weight(j+n)/weight(np.maximum(j, n))
        curl = 2+np.sqrt(2*(j+n)*(j+n+2))
        assert np.all(quotient*curl <= 9*(1+j+n))
        assert np.all(quotient*np.sqrt(n*(n+2)) <= 6*n)
        assert np.all(quotient < 3)
