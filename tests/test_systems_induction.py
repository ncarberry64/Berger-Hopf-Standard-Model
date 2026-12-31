"""Local coefficient checks. The finite matrices test launch identities only."""
import json
from math import pi

import numpy as np
import pytest

from scripts import bhsm_induction as study


MU = float(study.audit(study.ROOT)["mu0"])


def jets(mu, potential):
    # Exact Taylor recurrence for two free rest modes plus a scalar coupling
    # commuting with the moment and its current. No spatial field truncation
    # is used to infer persistence or solve the actual Maxwell feedback.
    X = np.array([[0., 1.], [1., 0.]])
    Z = np.diag([1., -1.])
    # Fourier control on a circle. Multiplication by 2 cos(x) shifts to
    # both neighbors. Five spare levels on each side keep boundary effects
    # out of every fourth-order coefficient. The two-state projection alone
    # would destroy the scalar potential's commutation with the local current.
    k = np.arange(12)-5+1.5
    shift = np.diag(np.ones(11), 1)
    T = np.kron(shift+shift.T, np.eye(2))
    mass = np.kron(np.eye(12), Z)
    H = np.kron(np.diag(-k), X)+mu*mass+potential*T
    initial = np.zeros(24)
    for j in (5, 6):
        u = np.linalg.eigh(-k[j]*X+mu*Z)[1][:, 1]
        initial[2*j:2*j+2] = u*np.sign(u[0])/np.sqrt(2)
    # Differentiate the recurrence in the imposed amplitude. At order four
    # there can be at most one insertion of the quadratic radius change.
    psi, change = [initial], [np.zeros_like(initial)]
    for j in range(4):
        forcing = pi**2*mu*mass@psi[j-2] if j >= 2 else 0.
        change.append(-1j*(H@change[j]+forcing)/(j+1))
        psi.append(-1j*(H@psi[j])/(j+1))
    def series(left, right):
        return np.array([sum(np.vdot(left[i], T@right[j-i]) for i in range(j+1)).real
                         for j in range(5)])
    return series(psi, psi), series(change, psi)+series(psi, change)


@pytest.mark.parametrize("mu,potential", [(MU, 0.), (MU, .013), (.45, .2)])
def test_matched_clock_and_launch(mu, potential):
    data = study.coefficients(mu)
    fixed, delta = jets(mu, potential)
    np.testing.assert_allclose(delta[:4], 0, atol=2e-15)
    assert fixed[0] == pytest.approx(data["charge_moment_at_launch"])
    assert 2*fixed[2] == pytest.approx(data["common_initial_second_derivative"])
    assert delta[4] == pytest.approx(data["charge_fourth_order_equal_conformal_time"],
                                     rel=1e-10, abs=1e-18)
    proper = delta[4]-2*pi**2*fixed[2]/3
    assert proper == pytest.approx(data["charge_fourth_order_equal_proper_time"], abs=1e-12)


def test_total_energy_variation_at_fixed_initial_spinors():
    # The field is held in conformal units. Its physical energy scales as 1/R.
    data = study.coefficients(MU)
    field = study.launch(MU)["electric_cost"]
    def energy(r):
        return 2*sum((k*k/r+MU**2)/np.hypot(k, MU) for k in (1.5, 2.5))+field/r

    h = 1.e-5
    slope = (energy(1+h)-energy(1-h))/(2*h)
    assert pi*pi*slope == pytest.approx(data["R0_energy_second_order_either_clock"], rel=2e-10)


def test_frozen_launch_and_scope(tmp_path):
    saved = study.audit(study.ROOT)
    assert json.loads((study.ROOT/study.OUTPUT).read_bytes()) == saved
    assert not any(saved[k] for k in ("sustained_induction_established", "inertia_derived",
                   "electron_spin_derived", "parent_solved", "formal_promotion", "physical_prediction"))
    p = tmp_path/study.PARENT
    p.parent.mkdir(parents=True)
    p.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        study.audit(tmp_path)
