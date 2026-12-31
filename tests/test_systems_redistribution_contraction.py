"""Check signed mass cancellation, strongly contracting neutral mode and budgets."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

from bhsm.systems import redistribution_contraction as study


BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"


def radius(t):
    return 1-.43*np.sin(np.pi*t/.8)**2


def test_large_contraction_satisfies_charged_neutral_mode_bounds():
    W = 869930.623
    kappa = 2/(15*np.pi**2)
    assert -2*np.log(radius(.4)) < float(study.TV)
    def rhs(t, u):
        p, l, n, dg, dh, bh = u
        h = -.43*np.pi/.8*np.sin(2*np.pi*t/.8)/radius(t)
        m2 = kappa*W*radius(t)**2/4
        return [3*l-2*h*p, -dg-p, -dh, kappa*np.sin(t)/6+m2*l,
                -3*bh+kappa*np.sin(t)/2+m2*n, 3*dh]
    sol = solve_ivp(rhs, [0., .8], [0., 0., 0., -kappa/6, 0., 0.], method="DOP853",
                    t_eval=np.linspace(0., .8, 501), rtol=1.e-11, atol=1.e-16)
    assert sol.success
    p, l, n, dg, dh, bh = sol.y
    np.testing.assert_allclose(-3*dg+kappa*W*radius(sol.t)**2*p/4, kappa*np.cos(sol.t)/2,
                               atol=1.e-13)
    _, harmonic, _ = study.potentials()
    assert max(1.05*np.sqrt(5)*(abs(p)/2+np.sqrt(.75*l*l+2*n*n/3))) < float(harmonic)


def test_signed_mass_against_direct_rest_perturbation():
    X, Z = np.array([[0, 1], [1, 0]]), np.diag([1, -1])
    k = np.array([1.5, 2.5])[:, None]
    mu = .0004459
    def rhs(t, z):
        leg = np.exp(-1j*k*t)*np.array([.5, -.5])
        return (-1j*(-k*(z.reshape(2, 2)@X)+mu*(radius(t)-1)*(leg@Z))).ravel()
    sol = solve_ivp(rhs, [0., .8], np.zeros(4, complex), method="DOP853",
                    rtol=1.e-11, atol=1.e-16, dense_output=True)
    assert sol.success
    for t in (.06, .4, .8):
        for d in (-.003, 0., .003):
            a, b = sol.sol(t)[::2]
            observed = (np.exp(1.5j*t)*(a-b*np.exp(1j*(t+d)))).real
            expected = quad(lambda u: mu*(radius(u)-1)/2*(
                np.sin(3*(t-u))-np.sin(5*(t-u)+d)), 0., t)[0]
            assert abs(observed-expected) < 1.e-14
            assert observed < 2.1e-5


def test_endpoints_and_guards(monkeypatch):
    args = [json.loads((BASE/(name+".json")).read_bytes()) for name in
            ("cycle", "recovery", "restoration", "induction", "parent_response", "finite_surface")]
    result = study.audit(*args)
    assert result["upper_block_rank_loss_with_neutral_feedback"]
    assert not result["physical_prediction"] and not result["parent_width_to_radius_law_proved"]
    assert min(study.faces()) > Q(".00001")
    assert min(study.faces(study.EXTRA)) > Q(".00001")
    assert study.remainder()[1] < study.remainder(Q(".0001"))[1] < study.remainder(study.EXTRA)[1]
    with pytest.raises(ValueError):
        study.faces(Q(".0005"))
    monkeypatch.setattr(study, "TV", Q("1.4"))
    with pytest.raises(ValueError):
        study.potentials()
