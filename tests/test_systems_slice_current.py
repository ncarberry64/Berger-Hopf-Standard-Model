"""Cross-check the two electromagnetic projections without a photon normalization."""
from fractions import Fraction as Q

import pytest
import sympy as sp

from bhsm.systems.slice_current import audit, breit, current, lowest, recover

I = sp.I
X = sp.Matrix([[0, 1], [1, 0]])
Y = sp.Matrix([[0, -I], [I, 0]])
Z = sp.diag(1, -1)
PAULI = [X, Y, Z]
ONE = sp.eye(2)
ZERO = (0, 0, 0)
tensor = sp.kronecker_product


def test_projected_charge_and_chiral_generator():
    beta = tensor(X, ONE)
    alpha = [tensor(Z, axis) for axis in PAULI]
    gamma5 = I*beta*(beta*alpha[0])*(beta*alpha[1])*(beta*alpha[2])
    assert gamma5 == tensor(Z, ONE)
    left = (sp.eye(4)-gamma5)/2
    t3, hyper = -left/2, left/2-sp.eye(4)
    assert t3+hyper == -sp.eye(4)
    r = Q(1, 5), Q(1, 3), Q(-2, 3)
    dr = 4, 2, -3
    values = current(2, 1, r, 0, 0, dr)
    spin = (ONE+Z)/2
    for offset, coords, prefix in [(ONE, r, ""), (sp.zeros(2), dr, "d_")]:
        matrix = tensor((offset+sum((a*b for a, b in zip(coords, PAULI)), sp.zeros(2)))/2, spin)
        for tag, g in (("t3", t3), ("y", hyper)):
            assert sp.trace(matrix*g) == values[prefix+tag+"_charge"]
            assert sp.trace(matrix*alpha[2]*g) == values[prefix+tag+"_current"]
        assert -sp.trace(matrix*alpha[2]) == values[prefix+"longitudinal"]


@pytest.mark.parametrize("s", [1, -1])
def test_killing_spinor_and_positive_curl_projection(s):
    radius = sp.Rational(1, 2)
    gradient = [I*s*g/(2*radius) for g in PAULI]
    # The matrix relation applies to both normalized spin states and their interference.
    assert sum((-I*g*h for g, h in zip(PAULI, gradient)), sp.zeros(2)) == 3*s*ONE
    d = [[h.H*g+g*h for g in PAULI] for h in gradient]
    for j in range(3):
        assert d[j][j] == sp.zeros(2)
        k, l = (j+1) % 3, (j+2) % 3
        assert d[k][l]-d[l][k] == 2*s*PAULI[j]/radius
    mode = lowest(4, 3*s, (Q(4, 5), 0, s*Q(3, 5)), 1, -2*s, (Q(33, 125), 0, -s*Q(44, 125)))
    assert mode["curl"] == 4*s
    assert mode["source_per_curl_amplitude"] == Q(-3, 20)
    assert mode["d_source_per_curl_amplitude"] == Q(-3, 250)
    assert mode["positive_curl_projection"] == (Q(-3, 5) if s == 1 else 0)
    assert mode["d_positive_curl_projection"] == (Q(44, 125) if s == 1 else 0)


def test_spatial_orthogonality_and_minimal_off_block_selection():
    # The two spin frames differ by the fundamental SU(2) element.
    # The spherical mean uses <a_i a_j>=delta_ij/4 on the unit quaternion.
    for g in PAULI:
        assert g+sum((h*g*h for h in PAULI), sp.zeros(2)) == sp.zeros(2)
    u = sp.Matrix([2, 1])/sp.sqrt(5)
    v = X*u
    assert (4*X+3*Z)*u == 5*u and (4*X-3*Z)*v == 5*v
    assert (u.H*Z*v)[0] == 0


def test_commutators_time_derivatives_and_inverse():
    rho = (Q(1, 5), Q(1, 3), Q(-2, 3))
    matrix = (ONE+rho[0]*X+rho[1]*Y+rho[2]*Z)/2
    h, dh = 4*X+3*Z, X-2*Z
    tangent = -I*(h*matrix-matrix*h)
    second = -I*(dh*matrix-matrix*dh+h*tangent-tangent*h)
    derivatives = tuple(Q(sp.expand(-sp.trace(op*Z))) for op in (matrix, tangent, second))
    assert recover(4, 3, 1, *derivatives) == rho
    drho = tuple(Q(sp.expand(sp.trace(op*tangent))) for op in PAULI)
    measured = current(4, 3, rho, 1, -2, drho)
    assert tuple(measured[k] for k in ("longitudinal", "current_slope", "d_current_slope")) == derivatives
    pair = audit()["phase_pair_current_and_two_time_derivatives"]
    assert pair == [["0", "-32/5", "-152/5"], ["0", "32/5", "-136/5"]]


def _leg(k, dk, m, dm, e):
    # Independent positive Dirac spinor and its moving normalization.
    assert e**2 == m**2+sum(x*x for x in k)
    de = sp.Rational(m*dm+sum(x*y for x, y in zip(k, dk)), e)
    spin = sp.Matrix([1, 0])
    w = (k[0]*X+k[1]*Y+k[2]*Z)*spin
    dw = (dk[0]*X+dk[1]*Y+dk[2]*Z)*spin
    scale = sp.sqrt(sp.Rational(e+m, 2*e))
    leg = scale*spin.col_join(w/(e+m))
    change = leg*((de+dm)/(e+m)-de/e)/2
    change += scale*sp.zeros(2, 1).col_join(dw/(e+m)-w*(de+dm)/(e+m)**2)
    assert (leg.H*leg)[0] == 1 and sp.expand((leg.H*change+change.H*leg)[0]) == 0
    return leg, change, de


def _matrix_currents(k, dk, e, q, dq, f, params):
    u, du, de = _leg(k, dk, 4, 1, e)
    v, dv, df = _leg(q, dq, 4, 1, f)
    gamma = [tensor(Z, ONE)]+[tensor(I*Y, axis) for axis in PAULI]
    # Covariant components of the transfer and its change.
    tr = [f-e]+[a-b for a, b in zip(k, q)]
    dt = [df-de]+[a-b for a, b in zip(dk, dq)]
    a, b, da, db = params
    result, tangent = [], []
    for g in gamma:
        isigma = [(h*g-g*h)/2 for h in gamma]
        pauli = sum((p*t/8 for p, t in zip(isigma, tr)), sp.zeros(4))
        dp = sum((p*t/8 for p, t in zip(isigma, dt)), sp.zeros(4))-pauli/4
        vertex = -gamma[0]*(a*g+b*pauli)
        change = -gamma[0]*(da*g+db*pauli+b*dp)
        result.append(sp.expand((v.H*vertex*u)[0]))
        tangent.append(sp.expand((dv.H*vertex*u+v.H*change*u+v.H*vertex*du)[0]))
    assert sp.expand(sum(t*j for t, j in zip(tr, result))) == 0
    assert sp.expand(sum(t*j+der*r for t, j, der, r in zip(tr, tangent, dt, result))) == 0
    return result, tangent


@pytest.mark.parametrize("params", [(1, 0, 0, 0), (1, 0, 0, Q(1, 3)), (Q(7, 8), Q(-2, 7), 4, 1)])
def test_current_with_moving_normalized_legs_and_ward_identity(params):
    # Oblique moving transfer with nonzero energy component.
    _matrix_currents((3, 0, 0), (-1, 2, 0), 5, (0, 0, 0), (1, -3, 4), 4, params)
    j, dj = _matrix_currents((-3, 0, 0), (2, 0, 0), 5, (3, 0, 0), (-2, 0, 0), 5, params)
    assert j[1] == dj[1] == j[3] == dj[3] == 0
    data = breit(4, 3, 5, 1, -2, Q(j[0]), Q(j[2]/I), Q(dj[0]), Q(dj[2]/I))
    assert tuple(data[k] for k in ("F1", "F2", "d_F1", "d_F2")) == params


def test_reject_inadmissible_data():
    with pytest.raises(ValueError, match="norm"):
        current(4, 3, (1, 0, 0), 0, 0, (1, 0, 0))
    with pytest.raises(ValueError, match="occupation"):
        current(4, 3, (1, 1, 0), 0, 0, ZERO)
    with pytest.raises(ValueError, match="singular"):
        recover(1, 0, 0, 0, 0, 0)
    with pytest.raises(ValueError, match="occupation"):
        recover(1, 3, 0, 0, 5, 0)
    with pytest.raises(ValueError, match="shell"):
        breit(4, 0, 4, 1, 0, -1, 0, 0, 0)
