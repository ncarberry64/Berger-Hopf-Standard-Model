"""Independent polynomial time evolution on S^3 without a two-mode projection."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import induction_node as node
from bhsm.systems import parent_excited as ex

DATA = Path(__file__).resolve().parents[1]/"artifacts/systems"
MU = float(json.loads((DATA/"induction.json").read_bytes())["mu0"])
I = np.eye(2)
X, Y, Z = ex.SPIN
ZERO = (0, 0, 0, 0)
BASIS = np.array([I, *(1j*q for q in ex.SPIN)])
# Linear vector fields on the four real coordinates of W.
ROT = np.array([[[np.trace(A.conj().T@B@C).real/2 for C in BASIS]
                 for A in BASIS] for B in BASIS[1:]])


def add(poly, key, value):
    poly[key] = poly.get(key, 0)+value


def apply(poly, derivative, local, linear):
    """Each coefficient is a rest-spin vector, indexed by coordinate powers."""
    out = {}
    for key, value in poly.items():
        add(out, key, local@value)
        for i in range(4):
            power = list(key)
            power[i] += 1
            if np.any(linear[i]):
                add(out, tuple(power), linear[i]@value)
            for j in range(4):
                if key[j] and np.any(ROT[:, j, i]):
                    lower = power.copy()
                    lower[j] -= 1
                    D = np.einsum("a,aij->ij", ROT[:, j, i], derivative)
                    add(out, tuple(lower), key[j]*(D@value))
    return out


def expansion(mu, block, eps, gamma, temporal):
    k, l = ex.K
    E1, E2 = np.hypot(ex.K, mu)
    w = E2-E1
    p = [ex.rest(j, mu) for j in (k, l)]
    # Find the endpoint by equating the two actual magnitudes.
    q = p[1][block]**2/(p[0][block]**2+p[1][block]**2)
    row = {ZERO: np.sqrt(q)*np.kron(p[0], I[0])}
    for key, B in zip(np.eye(4, dtype=int), BASIS):
        row[tuple(key)] = np.sqrt(1-q)*np.kron(p[1], 1j*Z@B@I[0])
    v = (p[0]@p[1])*np.sqrt(q*(1-q))/(12*np.pi**2)
    D = np.array([-1j*np.kron(X, sig) for sig in ex.SPIN])
    M = np.kron(mu*Z-1.5*X-E1*I, I)
    height = -4*gamma*(l/E2)*(1-q)*np.array([-1/3, -1/3, 2/3])
    L0 = np.zeros((4, 4, 4), complex)
    L1, L2 = L0.copy(), L0.copy()
    if temporal:
        # A = v grad(t) tau. Cubic vector terms at the pole are zero.
        L1 = 1j*v*np.einsum("ai,ajk->ijk", ROT[:, 3], D)
    else:
        # Coulomb gauge, including the second derivative of the potential.
        L0[3] = -v*np.eye(4)
        L2[3] = v*w*w*np.eye(4)/2
    ops = [(D, M, L0), (0*D, 0*M, L1),
           (-height[:, None, None]*D, eps*np.pi**2*mu*np.kron(Z, I), L2)]
    psi = [row]
    for j in range(4):
        nxt = {}
        for n in range(min(j+1, 3)):
            for key, value in apply(psi[j-n], *ops[n]).items():
                add(nxt, key, -1j*value/(j+1))
        psi.append(nxt)
    # Evaluate on the unperturbed moving ray. A cubic correction to the
    # angle alters only the imaginary part through this order.
    sn = np.array([0., -w, 0., w**3/6, 0.])
    cs = np.array([1., 0., -w*w/2, 0., w**4/24])
    answer = np.zeros(5, complex)
    for j, poly in enumerate(psi):
        for (a, b, c, d), value in poly.items():
            if b or c:
                continue
            tr = np.ones(1)
            for vector in [sn]*a+[cs]*d:
                tr = np.convolve(tr, vector)[:5]
            answer[j:j+min(len(tr), 5-j)] += value[2*block]*tr[:5-j]
    assert np.max(abs(answer[:3])) < 3.e-15
    assert abs(answer[3].real) < 3.e-15
    if not temporal:
        # Remove the local scalar phase before solving the angular equation.
        # exp(i integral Phi) = 1 - i v tau + O(tau^2) at this pole.
        answer[4] -= 1j*v*answer[3]
    slope = p[0][block]/(4*np.sqrt(q)*(1-q))
    return -answer[4].real/slope


@pytest.mark.parametrize("mu,block", [(MU, 0), (MU, 1), (.6, 0), (.6, 1)])
def test_moving_zero_in_both_gauges(mu, block):
    row = node.endpoint(mu, block)
    for eps, gamma in ((0, 0), (1/128, 0), (0, .23)):
        expected = (row["static_round_electric"]+eps*row["radius_per_epsilon"]
                    +gamma*row["invariant_shear_per_gamma"])
        for temporal in (True, False):
            assert expansion(mu, block, eps, gamma, temporal) == pytest.approx(expected, abs=2.e-14)


def test_locus_is_not_a_lifetime_or_a_change_of_degree():
    result = node.audit(*(json.loads((DATA/(name+".json")).read_bytes())
                          for name in ("induction", "parent_response", "finite_surface")))
    assert result["initially_linked_preparations_with_early_rank_loss_exist_on_round_control"]
    assert not result["rank_loss_at_equal_weights_established"]
    assert not result["degree_after_a_zero_determined"]
    assert not result["full_metric_evolution_solved"]
