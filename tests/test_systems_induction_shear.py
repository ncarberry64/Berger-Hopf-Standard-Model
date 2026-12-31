"""Independent launch derivatives from the local Dirac and Maxwell operators."""
import json
from itertools import combinations, product
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import induction_shear as geometry
from bhsm.systems import parent_excited as ex

DATA = Path(__file__).resolve().parents[1]/"artifacts/systems"
MU = float(json.loads((DATA/"induction.json").read_bytes())["mu0"])
I = np.eye(2)
X, Y, Z = ex.SPIN
XI, ZI = np.kron(X, I), np.kron(Z, I)
VELOCITY = np.array([np.kron(X, sig) for sig in ex.SPIN])


def sphere():
    # The 24-cell integrates polynomials through degree five on S^3.
    for i, j in combinations(range(4), 2):
        for a, b in product((-1., 1.), repeat=2):
            yield (a*np.eye(4)[i]+b*np.eye(4)[j])/np.sqrt(2)


def local_variation(mu, s, source, vector_on):
    L, H = np.sqrt([(1+s)/2, (1-s)/2])
    low, high = [ex.rest(k, mu) for k in ex.K]
    potential = 4*(low@high)*(2*L*H)/(96*np.pi**2)
    E1, E2 = np.hypot(ex.K, mu)
    # Pressure difference from varying the two inverse lengths at fixed volume.
    h = (1-source)*(high@X@high)*np.array([-2/3, -2/3, 4/3])
    f = (-1.5*XI+mu*ZI)
    def D(value, grad):
        return f@value-1j*sum(M@g for M, g in zip(VELOCITY, grad))

    def change(grad):
        return 1j*sum(j*M@g for j, M, g in zip(h, VELOCITY, grad))

    P = np.zeros((2, 4, 4, 2), complex)
    charge = 0.
    for pt in sphere():
        t = -pt[3]
        W = pt[0]*I+1j*np.einsum("i,ijk->jk", pt[1:], ex.SPIN)
        T = 1j*Z@W
        dT = np.array([-Z@sig@W for sig in ex.SPIN])
        dt = np.trace(dT, axis1=1, axis2=2).real/2
        # The transverse correction is fixed by keeping the electric
        # displacement unchanged through second order.
        grad2 = np.array([[np.trace(-1j*Z@sig@q@W).real/2 for sig in ex.SPIN]
                          for q in ex.SPIN])
        assert abs(np.trace(h[:, None]*grad2)) < 1.e-14
        A3 = vector_on*2*potential*h*dt/3
        low0 = L*np.kron(low[:, None], I)
        high0 = H*np.kron(high[:, None], T)
        p0 = low0+high0
        g0 = np.array([H*np.kron(high[:, None], g) for g in dT])
        p1 = -1j*(D(p0, g0)+potential*t*p0)
        np.testing.assert_allclose(p1, -1j*(E1*low0+E2*high0+potential*t*p0), atol=2.e-15)
        g1 = -1j*((E2+potential*t)*g0+potential*dt[:, None, None]*p0)
        p3 = -1j*change(g0)/3
        gg = np.array([[-1j*H*np.kron(high[:, None], Z@sig@q@W)
                        for sig in ex.SPIN] for q in ex.SPIN])
        g3 = np.array([-1j*change(row)/3 for row in gg])
        p4 = -1j*(D(p3, g3)+potential*t*p3+change(g1)
                  -np.einsum("i,ijk->jk", A3, VELOCITY)@p0)/4
        charge += 4*t*(np.vdot(p0, p4)+np.vdot(p1, p3)).real/24
        for i, p in enumerate((p0, p1, p3, p4)):
            P[0, i] += p/24
            P[1, i] += np.kron(I, T.conj().T)@p/24
    l, u = [(np.vdot(q[0], q[3])+np.vdot(q[1], q[2])).real for q in P]
    assert abs(l+u) < 8.e-15
    return charge, l-u-s*(l+u)


@pytest.mark.parametrize("mu,s,source", [(MU, 0, 0), (MU, MU/30, 0),
                                         (.51, -.27, -.27), (.7, .12, .12)])
def test_full_spatial_fourth_order_source(mu, s, source):
    expected = geometry.shear(mu, s, source)
    for enabled in (True, False):
        d, ds = local_variation(mu, s, source, enabled)
        key = "total" if enabled else "direct"
        assert d == pytest.approx(expected["charge_moment_fourth_order"], abs=1.e-13)
        assert ds == pytest.approx(expected["relative_weight_fourth_order_"+key], abs=1.e-13)


def test_volume_preserving_berger_derivative_and_energy_exchange():
    for s in (-.1, 0, .31):
        row = geometry.shear(MU, s)
        def spectrum(v):
            A, C = np.exp(-v/3), np.exp(2*v/3)
            return np.array([-1/C-C/(2*A*A), -2/A-C/(2*A*A)])

        step = 1.e-5
        deriv = (spectrum(step)-spectrum(-step))/(2*step)
        np.testing.assert_allclose(deriv, [0, -4/3], atol=2.e-10)
        load = -2*(1-s)*deriv[1]*(ex.rest(2.5, MU)@X@ex.rest(2.5, MU))
        assert load == pytest.approx(-2*row["invariant_pressure_strength"]/3)
        h = row["axial_log_length_second_order"]*np.array([-.5, -.5, 1.])
        assert 2*(h@h) == pytest.approx(-row["conformal_energy_work_second_order"])


def test_matched_launch_and_symmetry():
    args = [json.loads((DATA/(n+".json")).read_bytes())
            for n in ("induction", "parent_response", "finite_surface")]
    out = geometry.audit(*args)
    assert out["initial_relative_weight_feedback_is_restoring"]
    assert not out["uniform_stability_established"]
    assert not out["physical_prediction"]
