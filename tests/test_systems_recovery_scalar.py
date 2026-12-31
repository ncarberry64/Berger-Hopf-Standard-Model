"""Independent neutral loads, work/charge identities and rotating mass propagator."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import recovery_scalar as study
from bhsm.systems.parent_excited import K, SPIN, columns, rest, texture

X, Y, Z = SPIN
I = np.eye(2)


def records():
    root = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((root/(name+".json")).read_bytes()) for name in
            ("restoration", "induction", "parent_response", "finite_surface", "baseline")]


@pytest.mark.parametrize("s", [-.2, 0., .37])
def test_local_generators_and_gauss(s):
    mu, W = .41, 9.
    row = study.launch(mu, s, W)
    modes = [np.sqrt(1+(-1)**j*s)*rest(k, mu) for j, k in enumerate(K)]
    # Build deficits by reversing the actual opposite point.
    for point in np.vstack((np.eye(4), [.5, -.5, -.5, .5])):
        occupied = columns(modes, texture(point))[0]
        deficit = columns(modes, texture(-point))[1]

        def signed(generator):
            def expectation(psi):
                return np.vdot(psi, np.einsum("ij,jkl->ikl", generator, psi))
            return expectation(occupied)-expectation(deficit)

        rho = -4*row["d"]*point[-1]
        assert signed(I) == pytest.approx(rho)
        assert signed(X) == pytest.approx(-4*row["x"])
        assert signed(Y) == pytest.approx(0)
        assert signed(Z) == pytest.approx(4*row["z"])
        P = row["momentum"]
        assert signed((X-I)/4)+P/2 == pytest.approx(-rho/4)
        assert signed(-(3*I+X)/4)-P/2 == pytest.approx(-3*rho/4)
        assert signed((X-I)/4)+(P-rho/4)/2 == pytest.approx(-3*rho/8)
    # The signed coordinate axes integrate all cubics exactly by symmetry.
    t = np.r_[np.eye(4), -np.eye(4)][:, -1]
    kinetic = (row["momentum"]-row["d"]*t)**2/(2*W)
    assert np.mean(t*kinetic) == pytest.approx(row["photon_only_energy_dipole"])
    assert row["longitudinal"]/row["electric"] == pytest.approx(16/15)


def test_torque_work_and_source_sensitivity():
    mu, W, k = .16, 8., .27
    a, b, da, db = .95, -.17, .18, .05
    spinor = np.array([1.+.1j, -.7j])
    H = -K[0]*X+mu*(a*Z-b*Y)

    def mean(op):
        return np.vdot(spinor, op@spinor)

    radial = W*k*(a*a+b*b-1)
    dPa, dPb = -a*radial-mu*mean(Z), -b*radial+mu*mean(Y)
    assert mean(1j*(H@X-X@H))/2+a*dPb-b*dPa == pytest.approx(0)
    work = da*dPa+db*dPb+radial*(a*da+b*db)
    assert mean(mu*(da*Z-db*Y))+work == pytest.approx(0)
    threshold = study.launch(mu, 0., W)["critical_inertia"]
    assert study.launch(mu, 0., threshold)["radial_acceleration"] == pytest.approx(0)
    assert study.launch(mu, 0., 2*threshold)["radial_acceleration"] < 0
    assert study.launch(mu, 0., threshold/2)["radial_acceleration"] > 0


@pytest.mark.parametrize("j", [0, 1])
def test_edge_against_exact_rotating_mass(j):
    mu, W, h = .2, 11., .003
    edge = study.edge(mu, j, W)
    beta = edge["phase_rate"]
    for aligned in (True, False):
        def evolved(k, t):
            H = -(k+beta/2)*X+mu*Z
            state = expm(-1j*t*H)@rest(k, mu)
            return (state if aligned else expm(-1j*t*beta*X/2)@state)[j]

        def coefficients(t):
            first, second = (evolved(k, t) for k in K)
            left, right = abs(first)**2, abs(second)**2
            initial_weight = (right-left)/(right+left)
            return np.array([(initial_weight-edge["s_at_launch"])/t**2,
                             np.angle(first/second)/t])

        shift, rate = (4*coefficients(h/2)-coefficients(h))/3
        expected = edge[("aligned" if aligned else "temporal")+"_s_second_order"]
        assert shift == pytest.approx(expected, abs=5e-10)
        free = np.hypot(K[1], mu)-np.hypot(K[0], mu)
        delta = edge["aligned_angular_rate_change"] if aligned else 0.
        assert rate-free == pytest.approx(delta, abs=2.e-10)


def test_same_controls_and_input_guards():
    args = records()
    result = study.audit(*args)
    assert not result["physical_prediction"]
    assert float(result["aligned_width_second_order"]) < 0
    row = result["equal_weights"]
    assert float(row["mass_second_order"]) == pytest.approx(1.069778e-15, abs=1e-21)
    assert float(row["scalar_kinetic"]) == pytest.approx(2.299034e-6)
    altered = deepcopy(args)
    altered[0]["results"]["moving_nodes"]["upper_edge_B"]["s_at_launch"] = "0"
    with pytest.raises(ValueError):
        study.audit(*altered)
    with pytest.raises(ValueError):
        study.launch(.1, 0., -1.)
